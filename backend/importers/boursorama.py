"""Parseur du format d'export Boursorama (un format parmi d'autres).

Format réel de l'export Boursorama (XLSX ou CSV), SANS ligne d'en-tête,
12 colonnes dans cet ordre :

    0  date_operation     date de l'opération
    1  date_valeur        date de valeur
    2  libelle            libellé brut
    3  marchand           nom du marchand normalisé par Boursorama
    4  categorie_bourso   catégorie attribuée par Boursorama
    5  groupe_bourso      groupe de catégories Boursorama
    6  montant            négatif = débit, positif = crédit
    7  (colonne vide)
    8  num_compte         numéro de compte
    9  banque             nom de la banque
    10 solde              solde du compte après l'opération
    11 pointe             indicateur de pointage

Ce module ne fait QUE produire des transactions normalisées (dicts) ; la
persistance idempotente est gérée par `statement_importer` (générique, commun
à tous les formats). Convention du repo : montants stockés POSITIFS, `type`
distingue 'income'/'expense' ; le montant signé sert au sens et à la clé
d'idempotence (`import_hash` = sha256(date|libelle|montant)).

⚠️ Le **solde NE FAIT PAS** partie de la clé d'idempotence. Boursorama recalcule
la colonne « solde » (solde courant reconstitué) à chaque export : après un
nouveau crédit, toutes les lignes historiques se retrouvent décalées du même
montant. Inclure le solde dans le hash faisait passer la *même* opération pour
deux opérations distinctes lors d'un ré-import qui se chevauche → doublons
massifs (cf. data-loss patrimoine de juin 2026). Les vraies répétitions du même
jour restent gérées par le suffixe d'occurrence (#0, #1, …) côté importeur.
"""

import hashlib
from datetime import datetime

import pandas as pd

from backend.importers.statement_importer import CATEGORIE_NON_CLASSEE

SOURCE = "boursorama"

# Noms logiques des 12 colonnes, dans l'ordre exact de l'export Boursorama.
BOURSO_COLUMNS = [
    "date_operation",
    "date_valeur",
    "libelle",
    "marchand",
    "categorie_bourso",
    "groupe_bourso",
    "montant",
    "vide",
    "num_compte",
    "banque",
    "solde",
    "pointe",
]


# ---------------------------------------------------------------------------
# Helpers de parsing (formats français : dates JJ/MM/AAAA, décimales à virgule)
# ---------------------------------------------------------------------------

def _parse_amount(valeur):
    """Convertit un montant Boursorama en float (None si vide/illisible)."""
    if valeur is None or (isinstance(valeur, float) and pd.isna(valeur)):
        return None
    if isinstance(valeur, (int, float)):
        return float(valeur)
    texte = str(valeur).strip()
    if not texte:
        return None
    texte = texte.replace("\xa0", "").replace(" ", "")
    texte = texte.replace(",", ".")
    try:
        return float(texte)
    except ValueError:
        return None


def _parse_date(valeur):
    """Convertit une date Boursorama en 'YYYY-MM-DD' (None si illisible)."""
    if valeur is None or (isinstance(valeur, float) and pd.isna(valeur)):
        return None
    if isinstance(valeur, (datetime, pd.Timestamp)):
        return valeur.strftime("%Y-%m-%d")
    texte = str(valeur).strip()
    if not texte:
        return None
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%m-%Y"):
        try:
            return datetime.strptime(texte, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    try:
        dt = pd.to_datetime(texte, dayfirst=True, errors="coerce")
        if pd.isna(dt):
            return None
        return dt.strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return None


def _compute_hash(date_iso, libelle, montant):
    """Clé naturelle d'idempotence : sha256(date|libelle|montant).

    Le solde est volontairement EXCLU (cf. docstring du module) : il varie d'un
    export à l'autre pour une même opération et casserait la déduplication au
    ré-import.
    """
    montant_norm = "" if montant is None else f"{montant:.2f}"
    libelle_norm = (libelle or "").strip()
    cle = f"{date_iso}|{libelle_norm}|{montant_norm}"
    return hashlib.sha256(cle.encode("utf-8")).hexdigest()


def _detect_csv_separator(chemin):
    """Détecte le séparateur d'un CSV Boursorama (';' privilégié)."""
    with open(chemin, "r", encoding="utf-8-sig") as f:
        for ligne in f:
            if ligne.strip():
                premiere = ligne
                break
        else:
            return ";"
    candidats = [";", "\t", ","]
    comptes = {sep: premiere.count(sep) for sep in candidats}
    meilleur = max(candidats, key=lambda s: comptes[s])
    return meilleur if comptes[meilleur] > 0 else ";"


def read_boursorama_file(path):
    """Lit un export Boursorama (XLSX ou CSV, sans en-tête) -> DataFrame à 12
    colonnes nommées d'après BOURSO_COLUMNS."""
    chemin = str(path)
    extension = chemin.lower().rsplit(".", 1)[-1] if "." in chemin else ""

    if extension in ("xlsx", "xls"):
        df = pd.read_excel(chemin, header=None)
    else:
        separateur = _detect_csv_separator(chemin)
        df = pd.read_csv(
            chemin,
            header=None,
            sep=separateur,
            engine="python",
            dtype=str,
            keep_default_na=False,
        )

    if df.shape[1] < len(BOURSO_COLUMNS):
        raise ValueError(
            f"Format inattendu : {df.shape[1]} colonnes lues, "
            f"{len(BOURSO_COLUMNS)} attendues dans l'export Boursorama."
        )
    df = df.iloc[:, : len(BOURSO_COLUMNS)].copy()
    df.columns = BOURSO_COLUMNS
    return df


def _row_to_transaction(row, categorizer):
    """Ligne brute Boursorama -> dict normalisé, ou None si ce n'est pas une
    vraie opération (en-tête résiduelle, ligne vide, etc.)."""
    date_iso = _parse_date(row["date_operation"])
    montant = _parse_amount(row["montant"])
    if date_iso is None or montant is None:
        return None

    libelle = (str(row["libelle"]).strip() if row["libelle"] is not None else "") or ""
    marchand = (str(row["marchand"]).strip() if row["marchand"] is not None else "") or ""
    solde = _parse_amount(row["solde"])

    categorie, sous_categorie, expense_type = CATEGORIE_NON_CLASSEE, None, None
    if categorizer is not None:
        categorie, sous_categorie, expense_type = categorizer.categorize(libelle, marchand)

    return {
        "date": date_iso,
        "value_date": _parse_date(row["date_valeur"]),
        "type": "expense" if montant < 0 else "income",
        "label": libelle,
        "merchant": marchand or None,
        "amount": abs(montant),
        "category": categorie or CATEGORIE_NON_CLASSEE,
        "subcategory": sous_categorie,
        "expense_type": expense_type,
        "balance": solde,
        "account": (str(row["num_compte"]).strip() or None) if row["num_compte"] is not None else None,
        "bank": (str(row["banque"]).strip() or None) if row["banque"] is not None else None,
        "import_hash": _compute_hash(date_iso, libelle, montant),
    }


def parse(path, categorizer=None):
    """Lit un export Boursorama et renvoie ``(rows_read, [transactions])``.

    Interface de parseur attendue par `statement_importer` : retourne le nombre
    de lignes lues et la liste des transactions normalisées (lignes invalides
    écartées). La persistance/idempotence est faite par l'importeur générique.
    """
    df = read_boursorama_file(path)
    rows_read = int(len(df))
    transactions = []
    for _, row in df.iterrows():
        tx = _row_to_transaction(row, categorizer)
        if tx is not None:
            transactions.append(tx)
    return rows_read, transactions
