"""Parseur de relevé N26 (export CSV à en-tête, décimale point).

En-tête type de l'export N26 (format récent) :
    Booking Date, Value Date, Partner Name, Partner Iban, Type,
    Payment Reference, Account Name, Amount (EUR), Original Amount,
    Original Currency, Exchange Rate
(L'ancien format expose : Date, Payee, ..., Amount (EUR) — couvert par les
candidats ci-dessous.)
"""

from backend.importers._csv_format import CsvFormat, parse_with_format

FORMAT = CsvFormat(
    source="n26",
    bank="N26",
    date_cols=["Booking Date", "Date", "Value Date"],
    label_cols=["Partner Name", "Payee", "Merchant"],
    amount_cols=["Amount (EUR)", "Amount"],
    merchant_cols=["Partner Name", "Payee"],
    account_cols=["Account Name", "Account number"],
    date_formats=["%Y-%m-%d"],
    decimal=".",
    separators=[",", ";"],
)


def parse(path, categorizer=None):
    return parse_with_format(path, FORMAT, categorizer)
