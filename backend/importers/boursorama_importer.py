"""
Importeur d'export bancaire Boursorama vers la table `transactions`.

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

Mapping vers la table `transactions` existante (créée à l'origine par
`backend/models/transaction_model.py`). On conserve la convention du repo :
les montants sont stockés POSITIFS, et la colonne `type` distingue
'income' / 'expense'. Le montant signé d'origine sert uniquement à déterminer
le sens et à calculer la clé d'idempotence.

Idempotent : aucune ligne dupliquée si on réimporte le même fichier. La clé
naturelle est un hash sha256 de (date_operation | libelle | montant | solde),
stocké dans la colonne `import_hash` (index UNIQUE).
"""

import hashlib
import sqlite3
from datetime import datetime

import pandas as pd

# Chemin par défaut de la base, aligné sur le reste du backend.
DB_FILE = "budget.db"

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

# Catégorie par défaut pour les lignes qu'aucune règle ne reconnaît.
CATEGORIE_NON_CLASSEE = "Non catégorisé"


# ---------------------------------------------------------------------------
# L0 — Schéma : table transactions + colonnes d'import (migrations idempotentes)
# ---------------------------------------------------------------------------

def ensure_transactions_schema(conn):
    """Garantit que la table `transactions` existe et possède les colonnes
    nécessaires à l'import bancaire.

    On reproduit ici le `CREATE TABLE` courant de `backend/db.py::init_db()`
    (pour que l'import et la démo CLI fonctionnent SANS dépendre de PyQt6),
    puis on ajoute les colonnes manquantes via `ALTER TABLE` — même pattern
    idempotent que `backend/db.py`. Les `ALTER` couvrent aussi `subcategory`
    et `updated_at` pour les bases créées par une version antérieure du
    schéma (avant leur ajout dans le `CREATE TABLE` de base).
    """
    c = conn.cursor()
    # Schéma de base, identique à backend/db.py::init_db().
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Colonnes ajoutées pour l'import bancaire. `expense_type` est volontairement
    # distinct de `type` (income/expense) : il porte fixe/variable/optimisable.
    colonnes_import = {
        "merchant": "TEXT",
        "subcategory": "TEXT",
        "updated_at": "TIMESTAMP",
        "expense_type": "TEXT",
        "balance": "REAL",
        "value_date": "TEXT",
        "account": "TEXT",
        "bank": "TEXT",
        "import_hash": "TEXT",
    }
    for nom, type_sql in colonnes_import.items():
        try:
            c.execute(f"ALTER TABLE transactions ADD COLUMN {nom} {type_sql}")
        except sqlite3.OperationalError:
            # La colonne existe déjà.
            pass

    # Index UNIQUE pour l'idempotence. Les anciennes lignes (saisie manuelle)
    # ont import_hash NULL ; SQLite autorise plusieurs NULL dans un index UNIQUE,
    # donc elles ne gênent pas.
    c.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_transactions_import_hash "
        "ON transactions(import_hash)"
    )
    conn.commit()


# ---------------------------------------------------------------------------
# Helpers de parsing (formats français : dates JJ/MM/AAAA, décimales à virgule)
# ---------------------------------------------------------------------------

def _parse_amount(valeur):
    """Convertit un montant Boursorama en float.

    Gère les nombres déjà typés (XLSX) et les chaînes au format français
    ("-1 234,56", "12,30"). Retourne None si la valeur est vide/illisible.
    """
    if valeur is None or (isinstance(valeur, float) and pd.isna(valeur)):
        return None
    if isinstance(valeur, (int, float)):
        return float(valeur)
    texte = str(valeur).strip()
    if not texte:
        return None
    # Supprime espaces (y compris insécables) servant de séparateur de milliers.
    texte = texte.replace("\xa0", "").replace(" ", "")
    # Virgule décimale française -> point.
    texte = texte.replace(",", ".")
    try:
        return float(texte)
    except ValueError:
        return None


def _parse_date(valeur):
    """Convertit une date Boursorama en 'YYYY-MM-DD'.

    Gère les datetime/Timestamp (XLSX) et les chaînes ("JJ/MM/AAAA", etc.).
    Retourne None si illisible.
    """
    if valeur is None or (isinstance(valeur, float) and pd.isna(valeur)):
        return None
    if isinstance(valeur, (datetime, pd.Timestamp)):
        return valeur.strftime("%Y-%m-%d")
    texte = str(valeur).strip()
    if not texte:
        return None
    # Formats les plus probables d'abord.
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%m-%Y"):
        try:
            return datetime.strptime(texte, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    # Dernier recours : laisser pandas tenter (dates au format jour/mois).
    try:
        dt = pd.to_datetime(texte, dayfirst=True, errors="coerce")
        if pd.isna(dt):
            return None
        return dt.strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return None


def _compute_hash(date_iso, libelle, montant, solde):
    """Clé naturelle d'idempotence : sha256(date|libelle|montant|solde).

    On normalise les montants à deux décimales pour que le même fichier
    réimporté produise exactement le même hash.
    """
    montant_norm = "" if montant is None else f"{montant:.2f}"
    solde_norm = "" if solde is None else f"{solde:.2f}"
    libelle_norm = (libelle or "").strip()
    cle = f"{date_iso}|{libelle_norm}|{montant_norm}|{solde_norm}"
    return hashlib.sha256(cle.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Lecture du fichier (XLSX / CSV) -> DataFrame normalisé à 12 colonnes
# ---------------------------------------------------------------------------

def _detect_csv_separator(chemin):
    """Détecte le séparateur de colonnes d'un CSV Boursorama.

    On compte les candidats sur la première ligne non vide et on retient le plus
    fréquent. ';' est privilégié (format Boursorama) en cas d'égalité.
    """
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
    """Lit un export Boursorama (XLSX ou CSV, sans en-tête) et renvoie un
    DataFrame dont les colonnes sont nommées d'après BOURSO_COLUMNS.

    Les valeurs sont lues en chaînes brutes ; le typage (dates, montants) est
    fait plus loin par les helpers, pour rester robuste aux deux formats.
    """
    chemin = str(path)
    extension = chemin.lower().rsplit(".", 1)[-1] if "." in chemin else ""

    if extension in ("xlsx", "xls"):
        # header=None : pas de ligne d'en-tête dans l'export.
        df = pd.read_excel(chemin, header=None)
    else:
        # CSV : on détecte le séparateur sur la première ligne plutôt que de
        # laisser pandas le sniffer (les virgules décimales françaises le
        # trompent). Boursorama utilise ';'. Lecture en texte brut pour que nos
        # helpers gèrent les décimales à virgule.
        separateur = _detect_csv_separator(chemin)
        df = pd.read_csv(
            chemin,
            header=None,
            sep=separateur,
            engine="python",
            dtype=str,
            keep_default_na=False,
        )

    # On ne garde que les 12 premières colonnes et on les nomme.
    if df.shape[1] < len(BOURSO_COLUMNS):
        raise ValueError(
            f"Format inattendu : {df.shape[1]} colonnes lues, "
            f"{len(BOURSO_COLUMNS)} attendues dans l'export Boursorama."
        )
    df = df.iloc[:, : len(BOURSO_COLUMNS)].copy()
    df.columns = BOURSO_COLUMNS
    return df


def _row_to_transaction(row, categorizer):
    """Transforme une ligne brute Boursorama en dict prêt pour l'insertion,
    ou None si la ligne n'est pas une vraie opération (en-tête résiduelle, etc.).
    """
    date_iso = _parse_date(row["date_operation"])
    montant = _parse_amount(row["montant"])
    # Une vraie opération a au minimum une date ET un montant exploitables.
    if date_iso is None or montant is None:
        return None

    libelle = (str(row["libelle"]).strip() if row["libelle"] is not None else "") or ""
    marchand = (str(row["marchand"]).strip() if row["marchand"] is not None else "") or ""
    solde = _parse_amount(row["solde"])

    # Catégorisation : déléguée au moteur de règles si fourni (L2), sinon défaut.
    categorie, sous_categorie, expense_type = CATEGORIE_NON_CLASSEE, None, None
    if categorizer is not None:
        categorie, sous_categorie, expense_type = categorizer.categorize(libelle, marchand)

    return {
        "date": date_iso,
        "value_date": _parse_date(row["date_valeur"]),
        "type": "expense" if montant < 0 else "income",
        "label": libelle,
        "merchant": marchand or None,
        "amount": abs(montant),  # convention repo : montants positifs
        "category": categorie or CATEGORIE_NON_CLASSEE,
        "subcategory": sous_categorie,
        "expense_type": expense_type,
        "balance": solde,
        "account": (str(row["num_compte"]).strip() or None) if row["num_compte"] is not None else None,
        "bank": (str(row["banque"]).strip() or None) if row["banque"] is not None else None,
        "import_hash": _compute_hash(date_iso, libelle, montant, solde),
    }


# ---------------------------------------------------------------------------
# L1 — Import idempotent dans la table transactions
# ---------------------------------------------------------------------------

def import_file(path, db_path=DB_FILE, categorizer=None):
    """Importe un export Boursorama dans la table `transactions`.

    Args:
        path: chemin du fichier .xlsx ou .csv.
        db_path: chemin de la base SQLite.
        categorizer: objet optionnel exposant
            `categorize(libelle, marchand) -> (categorie, sous_categorie, type)`.
            Fourni par le moteur de règles (L2). Si None, tout est "Non catégorisé".

    Returns:
        dict de synthèse : rows_read, imported, skipped_duplicates,
        skipped_invalid, uncategorized.
    """
    df = read_boursorama_file(path)

    conn = sqlite3.connect(db_path)
    try:
        ensure_transactions_schema(conn)
        cursor = conn.cursor()

        # Hashes déjà présents en base (idempotence inter-imports).
        cursor.execute(
            "SELECT import_hash FROM transactions WHERE import_hash IS NOT NULL"
        )
        hashes_connus = {r[0] for r in cursor.fetchall()}

        resume = {
            "file": str(path),
            "rows_read": int(len(df)),
            "imported": 0,
            "skipped_duplicates": 0,
            "skipped_invalid": 0,
            "uncategorized": 0,
        }

        hashes_dans_fichier = set()
        # Compteur d'occurrences par clé de base : Boursorama réutilise le même
        # solde (fin de journée) sur toutes les lignes d'un jour, donc deux vraies
        # opérations identiques le même jour partagent la même clé de base. On
        # suffixe un index d'occurrence (#0, #1, ...) calculé dans l'ordre du
        # fichier : on garde ainsi les répétitions réelles tout en restant
        # idempotent au réimport (le même fichier régénère les mêmes index).
        occurrences = {}
        for _, row in df.iterrows():
            tx = _row_to_transaction(row, categorizer)
            if tx is None:
                resume["skipped_invalid"] += 1
                continue

            base = tx["import_hash"]
            index = occurrences.get(base, 0)
            occurrences[base] = index + 1
            h = f"{base}#{index}"
            tx["import_hash"] = h

            # Doublon : déjà en base OU déjà rencontré dans ce même fichier.
            if h in hashes_connus or h in hashes_dans_fichier:
                resume["skipped_duplicates"] += 1
                continue
            hashes_dans_fichier.add(h)

            cursor.execute(
                """
                INSERT OR IGNORE INTO transactions
                    (date, value_date, type, label, merchant, amount, category,
                     subcategory, expense_type, balance, account, bank, import_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tx["date"], tx["value_date"], tx["type"], tx["label"],
                    tx["merchant"], tx["amount"], tx["category"], tx["subcategory"],
                    tx["expense_type"], tx["balance"], tx["account"], tx["bank"],
                    tx["import_hash"],
                ),
            )
            # rowcount == 0 si l'INSERT OR IGNORE a été bloqué par l'index UNIQUE.
            if cursor.rowcount > 0:
                resume["imported"] += 1
                if tx["category"] == CATEGORIE_NON_CLASSEE:
                    resume["uncategorized"] += 1
            else:
                resume["skipped_duplicates"] += 1

        conn.commit()
        return resume
    finally:
        conn.close()
