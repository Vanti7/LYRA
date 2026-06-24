"""Tests du service des budgets (plafonds par catégorie)."""

import sqlite3

import pytest

from backend.services.budget_plan_service import BudgetPlanService


def _make_factory(path):
    def factory():
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        return conn

    return factory


@pytest.fixture
def service(tmp_path):
    f = _make_factory(str(tmp_path / "b.db"))
    conn = f()
    conn.execute(
        """
        CREATE TABLE budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL UNIQUE,
            amount REAL NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()
    return BudgetPlanService(connection_factory=f)


def test_set_and_list(service):
    service.set_budget("Alimentation", 400.0)
    service.set_budget("Transports", 150.0)
    b = {x["category"]: x["amount"] for x in service.list_budgets()}
    assert b == {"Alimentation": 400.0, "Transports": 150.0}


def test_upsert(service):
    service.set_budget("Alimentation", 400.0)
    service.set_budget("Alimentation", 450.0)
    b = service.list_budgets()
    assert len(b) == 1
    assert b[0]["amount"] == 450.0


def test_delete(service):
    service.set_budget("Loisirs", 200.0)
    service.delete_budget("Loisirs")
    assert service.list_budgets() == []
