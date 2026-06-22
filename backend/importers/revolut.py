"""Parseur de relevé Revolut (export CSV à en-tête, décimale point).

En-tête type de l'export Revolut :
    Type, Product, Started Date, Completed Date, Description, Amount, Fee,
    Currency, State, Balance
"""

from backend.importers._csv_format import CsvFormat, parse_with_format

FORMAT = CsvFormat(
    source="revolut",
    bank="Revolut",
    date_cols=["Completed Date", "Started Date", "Date"],
    label_cols=["Description"],
    amount_cols=["Amount"],
    balance_cols=["Balance"],
    account_cols=["Product"],
    date_formats=["%Y-%m-%d %H:%M:%S", "%Y-%m-%d"],
    decimal=".",
    separators=[",", ";", "\t"],
)


def parse(path, categorizer=None):
    return parse_with_format(path, FORMAT, categorizer)
