"""Tests du service métier budget (Phase 0 migration web).

Verrouillent le comportement extrait de `BudgetManager` vers `BudgetService` :
totaux, épargne, chargement et remise à zéro des transactions. On injecte une
base SQLite temporaire via `connection_factory` pour ne pas toucher budget.db.
"""

import sqlite3

import pytest

from backend.services.budget_service import BudgetService


def _make_factory(path):
    def factory():
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        return conn

    return factory


@pytest.fixture
def factory(tmp_path):
    f = _make_factory(str(tmp_path / "budget_test.db"))
    conn = f()
    conn.executescript(
        """
        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE savings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            target_amount REAL,
            description TEXT,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """
    )
    conn.commit()
    conn.close()
    return f


@pytest.fixture
def service(factory):
    return BudgetService(connection_factory=factory)


def test_add_income_and_expense_totals(service):
    service.add_income("Salaire", 2000.0, "Salaire", "2026-06-01")
    service.add_expense("Courses", 150.0, "Alimentation", "2026-06-02")
    assert service.get_total_income() == 2000.0
    assert service.get_total_expenses() == 150.0
    assert service.get_balance() == 1850.0


def test_totals_default_to_zero_when_empty(service):
    assert service.get_total_income() == 0.0
    assert service.get_total_expenses() == 0.0
    assert service.get_balance() == 0.0


def test_load_transactions_orders_recent_first(service):
    service.add_income("Vieux", 10.0, "Salaire", "2026-01-01")
    service.add_income("Recent", 20.0, "Salaire", "2026-06-01")
    txs = service.load_transactions()
    assert [t["label"] for t in txs] == ["Recent", "Vieux"]
    assert all(isinstance(t, dict) for t in txs)


def test_total_savings_uses_epargne_category(service):
    service.add_income("Dépôt", 300.0, "Epargne", "2026-06-03")
    service.add_expense("Retrait", 100.0, "Epargne", "2026-06-04")
    service.add_expense("Courses", 50.0, "Alimentation", "2026-06-05")
    assert service.get_total_savings() == 200.0  # 300 - 100, Alimentation exclue


def test_reset_data_clears_transactions(service):
    service.add_income("X", 10.0, "Salaire")
    service.reset_data()
    assert service.load_transactions() == []


def test_get_savings_creates_default_when_empty(service, factory):
    s = service.get_savings()
    assert s["amount"] == 0
    assert s["target_amount"] == 0
    conn = factory()
    n = conn.execute("SELECT COUNT(*) FROM savings").fetchone()[0]
    conn.close()
    assert n == 1


def test_update_savings_inserts_row(service, factory):
    service.get_savings()  # crée la ligne par défaut
    service.update_savings(500.0)
    conn = factory()
    amounts = [r[0] for r in conn.execute("SELECT amount FROM savings").fetchall()]
    conn.close()
    assert 500.0 in amounts


def test_set_savings_target_inserts_row(service, factory):
    service.get_savings()
    service.set_savings_target(1000.0)
    conn = factory()
    targets = [r[0] for r in conn.execute("SELECT target_amount FROM savings").fetchall()]
    conn.close()
    assert 1000.0 in targets
