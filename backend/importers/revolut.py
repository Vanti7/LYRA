"""Parseur de relevé Revolut (export CSV à en-tête).

En-têtes connus (selon la langue de l'export) :
    EN : Type, Product, Started Date, Completed Date, Description, Amount, Fee,
         Currency, State, Balance
    FR : Type, Produit, Date de début, Date de fin, Description, Montant, Frais,
         Devise, État, Solde
Le montant est auto-détecté (point ou virgule décimale).
"""

from backend.importers._csv_format import CsvFormat, parse_with_format

FORMAT = CsvFormat(
    source="revolut",
    bank="Revolut",
    date_cols=["Completed Date", "Date de fin", "Started Date", "Date de début", "Date"],
    label_cols=["Description"],
    amount_cols=["Amount", "Montant"],
    balance_cols=["Balance", "Solde"],
    account_cols=["Product", "Produit"],
    date_formats=["%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"],
    separators=[",", ";", "\t"],
)


def parse(path, categorizer=None):
    return parse_with_format(path, FORMAT, categorizer)
