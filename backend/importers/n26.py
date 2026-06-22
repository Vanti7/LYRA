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
    date_cols=["Booking Date", "Date de réservation", "Date", "Value Date", "Date de valeur"],
    label_cols=["Partner Name", "Bénéficiaire", "Payee", "Merchant"],
    amount_cols=["Amount (EUR)", "Montant (EUR)", "Amount", "Montant"],
    merchant_cols=["Partner Name", "Bénéficiaire", "Payee"],
    account_cols=["Account Name", "Numéro de compte", "Account number"],
    date_formats=["%Y-%m-%d", "%d/%m/%Y"],
    separators=[",", ";"],
)


def parse(path, categorizer=None):
    return parse_with_format(path, FORMAT, categorizer)
