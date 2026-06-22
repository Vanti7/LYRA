"""Tests des parseurs multi-banques (formats CSV à en-tête).

Revolut et N26 utilisent leurs en-têtes réels documentés. SG/Bling sont testés
sur un format hypothétique (à valider sur un vrai export) : ces tests valident
surtout la plomberie (mapping par nom de colonne, débit/crédit, signe).
"""

import sqlite3

import pytest

from backend.importers import statement_importer as si
from backend.importers._csv_format import parse_amount


def _write(path, content):
    path.write_text(content, encoding="utf-8")
    return str(path)


def _rows(db):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    rows = {r["label"]: r for r in conn.execute(
        "SELECT label, type, amount, bank, account, balance FROM transactions"
    )}
    conn.close()
    return rows


REVOLUT = """Type,Product,Started Date,Completed Date,Description,Amount,Fee,Currency,State,Balance
CARD_PAYMENT,Current,2026-06-01 10:00:00,2026-06-01 10:00:00,Carrefour,-23.50,0.00,EUR,COMPLETED,1976.50
TOPUP,Current,2026-06-02 09:00:00,2026-06-02 09:00:00,Salary,2000.00,0.00,EUR,COMPLETED,3976.50
"""

N26 = """Booking Date,Value Date,Partner Name,Partner Iban,Type,Payment Reference,Account Name,Amount (EUR),Original Amount,Original Currency,Exchange Rate
2026-06-01,2026-06-01,Carrefour,,Presentment,Card,Main,-23.50,,,
2026-06-02,2026-06-02,Employer,,Credit Transfer,Salary,Main,2000.00,,,
"""

SG = """Date;Libellé;Débit;Crédit;Solde
01/06/2026;CB CARREFOUR;23,50;;1976,50
02/06/2026;VIR SALAIRE;;2000,00;3976,50
"""


def test_revolut(tmp_path):
    db = str(tmp_path / "t.db")
    csv = _write(tmp_path / "revolut.csv", REVOLUT)
    resume = si.import_statement(csv, source="revolut", db_path=db)
    assert resume["imported"] == 2
    rows = _rows(db)
    assert rows["Carrefour"]["type"] == "expense"
    assert rows["Carrefour"]["amount"] == 23.50
    assert rows["Carrefour"]["bank"] == "Revolut"
    assert rows["Carrefour"]["account"] == "Current"
    assert rows["Carrefour"]["balance"] == 1976.50
    assert rows["Salary"]["type"] == "income"
    assert rows["Salary"]["amount"] == 2000.00


def test_n26(tmp_path):
    db = str(tmp_path / "t.db")
    csv = _write(tmp_path / "n26.csv", N26)
    resume = si.import_statement(csv, source="n26", db_path=db)
    assert resume["imported"] == 2
    rows = _rows(db)
    assert rows["Carrefour"]["type"] == "expense"
    assert rows["Carrefour"]["amount"] == 23.50
    assert rows["Carrefour"]["bank"] == "N26"
    assert rows["Employer"]["type"] == "income"
    assert rows["Employer"]["amount"] == 2000.00


def test_sg_debit_credit(tmp_path):
    db = str(tmp_path / "t.db")
    csv = _write(tmp_path / "sg.csv", SG)
    resume = si.import_statement(csv, source="sg", db_path=db)
    assert resume["imported"] == 2
    rows = _rows(db)
    assert rows["CB CARREFOUR"]["type"] == "expense"
    assert rows["CB CARREFOUR"]["amount"] == 23.50
    assert rows["CB CARREFOUR"]["bank"] == "Société Générale"
    assert rows["VIR SALAIRE"]["type"] == "income"
    assert rows["VIR SALAIRE"]["amount"] == 2000.00


def test_idempotent_revolut(tmp_path):
    db = str(tmp_path / "t.db")
    csv = _write(tmp_path / "revolut.csv", REVOLUT)
    si.import_statement(csv, source="revolut", db_path=db)
    r2 = si.import_statement(csv, source="revolut", db_path=db)
    assert r2["imported"] == 0
    assert r2["skipped_duplicates"] == 2


def test_list_sources_contains_all():
    sources = {s["source"] for s in si.list_sources()}
    assert {"boursorama", "revolut", "n26", "sg", "bling"} <= sources


REVOLUT_FR = """Type;Produit;Date de début;Date de fin;Description;Montant;Frais;Devise;État;Solde
CARD_PAYMENT;Current;2026-06-01 10:00:00;2026-06-01 10:00:00;Carrefour;-23,50;0,00;EUR;COMPLETED;1 976,50
TOPUP;Current;2026-06-02 09:00:00;2026-06-02 09:00:00;Salaire;2 000,00;0,00;EUR;COMPLETED;3 976,50
"""


def test_revolut_french_header_and_decimals(tmp_path):
    db = str(tmp_path / "t.db")
    csv = _write(tmp_path / "revolut_fr.csv", REVOLUT_FR)
    resume = si.import_statement(csv, source="revolut", db_path=db)
    assert resume["imported"] == 2
    rows = _rows(db)
    assert rows["Carrefour"]["type"] == "expense"
    assert rows["Carrefour"]["amount"] == 23.50
    assert rows["Carrefour"]["balance"] == 1976.50
    assert rows["Salaire"]["type"] == "income"
    assert rows["Salaire"]["amount"] == 2000.00


@pytest.mark.parametrize("raw,expected", [
    ("23.50", 23.50),
    ("23,50", 23.50),
    ("-23,50", -23.50),
    ("1 976,50", 1976.50),
    ("1,234.56", 1234.56),
    ("1.234,56", 1234.56),
    ("2 000,00", 2000.0),
    ("(12,30)", -12.30),
    ("", None),
    ("abc", None),
])
def test_parse_amount_autodetect(raw, expected):
    assert parse_amount(raw) == expected


def test_unknown_source_raises(tmp_path):
    csv = _write(tmp_path / "x.csv", "a,b\n1,2\n")
    with pytest.raises(ValueError):
        si.import_statement(csv, source="inconnue", db_path=str(tmp_path / "t.db"))
