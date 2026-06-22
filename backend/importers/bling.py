"""Parseur de relevé Bling (export CSV à en-tête, décimale virgule).

⚠️ needs_validation : le format d'export Bling n'est pas documenté
publiquement de façon stable. Les candidats ci-dessous sont une hypothèse
raisonnable (Date, Libellé, Montant ou Débit/Crédit) à confirmer sur un vrai
export.
"""

from backend.importers._csv_format import CsvFormat, parse_with_format

FORMAT = CsvFormat(
    source="bling",
    bank="Bling",
    date_cols=["Date", "Date opération", "Date de l'opération"],
    label_cols=["Libellé", "Libelle", "Description", "Label", "Nom"],
    amount_cols=["Montant", "Amount"],
    debit_cols=["Débit", "Debit"],
    credit_cols=["Crédit", "Credit"],
    balance_cols=["Solde", "Balance"],
    date_formats=["%d/%m/%Y", "%Y-%m-%d"],
    decimal=",",
    separators=[";", ","],
    needs_validation=True,
)


def parse(path, categorizer=None):
    return parse_with_format(path, FORMAT, categorizer)
