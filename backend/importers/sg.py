"""Parseur de relevé Société Générale (export CSV à en-tête, décimale virgule).

⚠️ needs_validation : le format d'export SG varie (colonnes Montant unique ou
Débit/Crédit séparés, parfois des lignes de métadonnées en tête). Les candidats
ci-dessous couvrent les variantes connues, mais le mapping doit être confirmé
sur un vrai export.
"""

from backend.importers._csv_format import CsvFormat, parse_with_format

FORMAT = CsvFormat(
    source="sg",
    bank="Société Générale",
    date_cols=["Date de l'opération", "Date opération", "Date comptabilisation", "Date"],
    label_cols=["Libellé", "Libelle", "Nature de l'opération", "Détail de l'écriture"],
    amount_cols=["Montant"],
    debit_cols=["Débit", "Debit"],
    credit_cols=["Crédit", "Credit"],
    balance_cols=["Solde"],
    date_formats=["%d/%m/%Y"],
    decimal=",",
    separators=[";", ","],
    needs_validation=True,
)


def parse(path, categorizer=None):
    return parse_with_format(path, FORMAT, categorizer)
