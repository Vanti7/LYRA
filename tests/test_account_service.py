"""Tests du service d'agrégation des comptes."""

import sqlite3

import pytest

from backend.services.account_service import AccountService


def _make_factory(path):
    def factory():
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        return conn

    return factory


@pytest.fixture
def factory(tmp_path):
    f = _make_factory(str(tmp_path / "acc.db"))
    conn = f()
    conn.executescript(
        """
        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, type TEXT, label TEXT, amount REAL, category TEXT,
            subcategory TEXT, account TEXT, bank TEXT, balance REAL,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
    )
    conn.commit()
    conn.close()
    return f


UID = 1


@pytest.fixture
def service(factory):
    return AccountService(UID, connection_factory=factory)


def _seed(factory, rows):
    conn = factory()
    conn.executemany(
        "INSERT INTO transactions (date, type, label, amount, category, account, bank, balance, user_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, " + str(UID) + ")",
        rows,
    )
    conn.commit()
    conn.close()


def test_overview_uses_latest_known_balance(service, factory):
    _seed(
        factory,
        [
            ("2026-05-01", "income", "Salaire", 2000.0, "Salaire", "ACC1", "BoursoBank", 2000.0),
            ("2026-05-10", "expense", "Courses", 150.0, "Alimentation", "ACC1", "BoursoBank", 1850.0),
        ],
    )
    ov = service.overview()
    assert ov["total_balance"] == 1850.0
    assert len(ov["accounts"]) == 1
    a = ov["accounts"][0]
    assert a["account"] == "ACC1"
    assert a["bank"] == "BoursoBank"
    assert a["balance"] == 1850.0
    assert a["transaction_count"] == 2
    assert a["last_date"] == "2026-05-10"


def test_multiple_accounts_aggregated(service, factory):
    _seed(
        factory,
        [
            ("2026-05-01", "income", "x", 1000.0, "Salaire", "A", "B1", 1000.0),
            ("2026-05-02", "income", "y", 500.0, "Salaire", "C", "B2", 500.0),
        ],
    )
    ov = service.overview()
    assert ov["total_balance"] == 1500.0
    assert {a["account"] for a in ov["accounts"]} == {"A", "C"}


def test_accounts_merge_leading_zeros(service, factory):
    # Même compte écrit avec/sans zéros initiaux -> un seul compte, dernier solde.
    _seed(
        factory,
        [
            ("2026-05-29", "income", "x", 100.0, "Salaire", "40953954", "BoursoBank", 2806.16),
            ("2026-06-15", "expense", "y", 50.0, "Alimentation", "00040953954", "BoursoBank", -655.84),
        ],
    )
    ov = service.overview()
    bourso = [a for a in ov["accounts"] if a["bank"] == "BoursoBank"]
    assert len(bourso) == 1
    assert bourso[0]["balance"] == -655.84
    assert bourso[0]["transaction_count"] == 2
    assert ov["total_balance"] == -655.84


def test_manual_transactions_without_account_use_net(service, factory):
    _seed(
        factory,
        [
            ("2026-05-01", "income", "x", 100.0, "Salaire", None, None, None),
            ("2026-05-02", "expense", "y", 30.0, "Alimentation", None, None, None),
        ],
    )
    a = service.overview()["accounts"][0]
    assert a["name"] == "Compte principal"
    assert a["balance"] == 70.0
