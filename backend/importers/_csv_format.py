"""Parseur générique de relevés CSV/XLSX **à en-tête**, piloté par configuration.

La plupart des banques (Revolut, N26, SG, Bling…) exportent un CSV avec une
ligne d'en-tête. Plutôt qu'un parseur positionnel par banque, on déclare pour
chaque banque les **noms de colonnes candidates** (date, libellé, montant ou
débit/crédit, solde, compte). Le matching se fait par nom (insensible à la
casse et aux accents), donc robuste au réordonnancement des colonnes.

Ajouter une banque = déclarer un `CsvFormat`. Boursorama reste à part (export
sans en-tête, parseur positionnel dédié).
"""

import hashlib
import unicodedata
from datetime import datetime

import pandas as pd

from backend.importers.statement_importer import CATEGORIE_NON_CLASSEE


class CsvFormat:
    """Configuration de mapping d'un format de relevé à en-tête."""

    def __init__(
        self,
        source,
        bank,
        date_cols,
        label_cols,
        amount_cols=(),
        debit_cols=(),
        credit_cols=(),
        balance_cols=(),
        account_cols=(),
        merchant_cols=(),
        date_formats=("%Y-%m-%d",),
        decimal=",",
        separators=(";", ",", "\t"),
        needs_validation=False,
    ):
        self.source = source
        self.bank = bank
        self.date_cols = date_cols
        self.label_cols = label_cols
        self.amount_cols = amount_cols
        self.debit_cols = debit_cols
        self.credit_cols = credit_cols
        self.balance_cols = balance_cols
        self.account_cols = account_cols
        self.merchant_cols = merchant_cols
        self.date_formats = date_formats
        self.decimal = decimal
        self.separators = separators
        # True tant que le mapping n'a pas été validé sur un vrai export.
        self.needs_validation = needs_validation


def _normalize(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode("ascii")
    return s.lower().strip()


def parse_amount(value, decimal=None):
    """Montant texte/typé -> float, avec **auto-détection** du séparateur décimal.

    Gère indifféremment "23.50", "23,50", "1 976,50", "1,234.56", parenthèses
    négatives, symboles € / EUR, espaces (y compris insécables). Le paramètre
    `decimal` est conservé pour compatibilité mais ignoré (détection auto).
    None si vide/illisible.
    """
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    t = str(value).strip()
    if not t:
        return None
    neg = False
    if t.startswith("(") and t.endswith(")"):
        neg, t = True, t[1:-1]
    t = t.replace("\xa0", "").replace(" ", "").replace(" ", "").replace("€", "").replace("EUR", "")
    if t.startswith("+"):
        t = t[1:]
    if t.startswith("-"):
        neg = not neg
        t = t[1:]
    if not t:
        return None

    has_dot, has_comma = "." in t, "," in t
    if has_dot and has_comma:
        # Le séparateur le plus à droite est la décimale ; l'autre = milliers.
        if t.rfind(",") > t.rfind("."):
            t = t.replace(".", "").replace(",", ".")
        else:
            t = t.replace(",", "")
    elif has_comma:
        # Virgule seule : décimale si 1–2 chiffres après (format FR), sinon milliers.
        t = t.replace(",", ".") if len(t.rsplit(",", 1)[1]) <= 2 else t.replace(",", "")
    elif has_dot and t.count(".") > 1:
        # Plusieurs points = séparateurs de milliers (ex. "1.234.567").
        t = t.replace(".", "")

    try:
        v = float(t)
    except ValueError:
        return None
    return -v if neg else v


def parse_date(value, formats):
    """Date texte/typée -> 'YYYY-MM-DD'. Essaie les formats fournis puis des
    fallbacks (datetime avec heure, jour-d'abord). None si illisible."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (datetime, pd.Timestamp)):
        return value.strftime("%Y-%m-%d")
    t = str(value).strip()
    if not t:
        return None
    for fmt in formats:
        try:
            return datetime.strptime(t, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    token = t.split("T")[0].split(" ")[0]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(token, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    dt = pd.to_datetime(t, dayfirst=True, errors="coerce")
    return None if pd.isna(dt) else dt.strftime("%Y-%m-%d")


def compute_hash(date_iso, libelle, montant):
    """Clé d'idempotence : sha256(date|libelle|montant).

    Le solde est volontairement EXCLU : il est recalculé d'un export à l'autre
    (solde courant reconstitué) et casserait la déduplication au ré-import de
    périodes qui se chevauchent. Les répétitions réelles du même jour sont
    gérées par le suffixe d'occurrence côté `statement_importer`.
    """
    montant_norm = "" if montant is None else f"{montant:.2f}"
    cle = f"{date_iso}|{(libelle or '').strip()}|{montant_norm}"
    return hashlib.sha256(cle.encode("utf-8")).hexdigest()


def _detect_sep(path, candidates):
    with open(path, "r", encoding="utf-8-sig") as f:
        header = ""
        for line in f:
            if line.strip():
                header = line
                break
    counts = {s: header.count(s) for s in candidates}
    best = max(candidates, key=lambda s: counts[s])
    return best if counts[best] > 0 else candidates[0]


def _read_table(path, separators):
    chemin = str(path)
    ext = chemin.lower().rsplit(".", 1)[-1] if "." in chemin else ""
    if ext in ("xlsx", "xls"):
        return pd.read_excel(chemin)  # ligne d'en-tête = ligne 0
    sep = _detect_sep(chemin, list(separators))
    return pd.read_csv(chemin, sep=sep, dtype=str, keep_default_na=False, engine="python")


def _pick(colmap, candidates):
    for cand in candidates:
        col = colmap.get(_normalize(cand))
        if col is not None:
            return col
    return None


def parse_with_format(path, fmt, categorizer=None):
    """Lit un relevé selon `fmt` -> ``(rows_read, [transactions])``."""
    df = _read_table(path, fmt.separators)
    colmap = {_normalize(c): c for c in df.columns}

    date_col = _pick(colmap, fmt.date_cols)
    label_col = _pick(colmap, fmt.label_cols)
    amount_col = _pick(colmap, fmt.amount_cols)
    debit_col = _pick(colmap, fmt.debit_cols)
    credit_col = _pick(colmap, fmt.credit_cols)
    balance_col = _pick(colmap, fmt.balance_cols)
    account_col = _pick(colmap, fmt.account_cols)
    merchant_col = _pick(colmap, fmt.merchant_cols)

    if date_col is None or label_col is None or (amount_col is None and debit_col is None and credit_col is None):
        raise ValueError(
            f"Format '{fmt.source}' : colonnes attendues introuvables dans l'en-tête "
            f"{list(df.columns)}. Le mapping doit être ajusté à ce relevé."
        )

    rows_read = int(len(df))
    transactions = []
    for _, row in df.iterrows():
        date_iso = parse_date(row[date_col], fmt.date_formats)
        if amount_col is not None:
            montant = parse_amount(row[amount_col], fmt.decimal)
        else:
            deb = parse_amount(row[debit_col], fmt.decimal) if debit_col else None
            cre = parse_amount(row[credit_col], fmt.decimal) if credit_col else None
            if cre not in (None, 0):
                montant = abs(cre)
            elif deb not in (None, 0):
                montant = -abs(deb)
            else:
                montant = None
        if date_iso is None or montant is None:
            continue

        label = str(row[label_col]).strip() if row[label_col] is not None else ""
        merchant = str(row[merchant_col]).strip() if merchant_col and row[merchant_col] is not None else ""
        solde = parse_amount(row[balance_col], fmt.decimal) if balance_col else None
        account = str(row[account_col]).strip() if account_col and row[account_col] is not None else None

        categorie, sous_categorie, expense_type = CATEGORIE_NON_CLASSEE, None, None
        if categorizer is not None:
            categorie, sous_categorie, expense_type = categorizer.categorize(label, merchant)

        transactions.append(
            {
                "date": date_iso,
                "value_date": None,
                "type": "expense" if montant < 0 else "income",
                "label": label,
                "merchant": merchant or None,
                "amount": abs(montant),
                "category": categorie or CATEGORIE_NON_CLASSEE,
                "subcategory": sous_categorie,
                "expense_type": expense_type,
                "balance": solde,
                "account": account or None,
                "bank": fmt.bank,
                "import_hash": compute_hash(date_iso, label, montant),  # solde exclu
            }
        )
    return rows_read, transactions
