"""Tests du service d'analyse (agrégations graphiques)."""

import sqlite3
from datetime import datetime

import pytest

from backend.services.analysis_service import AnalysisService


def _make_factory(path):
    def factory():
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        return conn

    return factory


@pytest.fixture
def factory(tmp_path):
    f = _make_factory(str(tmp_path / "analysis_test.db"))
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
    return AnalysisService(UID, connection_factory=factory)


def _seed(factory, rows):
    conn = factory()
    conn.executemany(
        "INSERT INTO transactions (date, type, label, amount, category, user_id) "
        "VALUES (?, ?, ?, ?, ?, " + str(UID) + ")",
        rows,
    )
    conn.commit()
    conn.close()


def test_expenses_by_category_sorted_desc_and_excludes_income(service, factory):
    _seed(
        factory,
        [
            ("2026-06-01", "expense", "Courses", 100.0, "Alimentation"),
            ("2026-06-02", "expense", "Resto", 50.0, "Alimentation"),
            ("2026-06-03", "expense", "Essence", 80.0, "Transports"),
            ("2026-06-04", "income", "Salaire", 2000.0, "Salaire"),
        ],
    )
    res = service.expenses_by_category()
    assert res[0] == {"category": "Alimentation", "total": 150.0}
    assert {r["category"]: r["total"] for r in res} == {"Alimentation": 150.0, "Transports": 80.0}


def test_monthly_flows_groups_income_and_expense(service, factory):
    m = datetime.now().strftime("%Y-%m")
    _seed(
        factory,
        [
            (f"{m}-05", "income", "Salaire", 2000.0, "Salaire"),
            (f"{m}-06", "expense", "Courses", 150.0, "Alimentation"),
            (f"{m}-07", "expense", "Essence", 50.0, "Transports"),
        ],
    )
    res = service.monthly_flows(months_back=2)
    row = next(r for r in res if r["month"] == m)
    assert row["income"] == 2000.0
    assert row["expense"] == 200.0


def test_monthly_flows_empty(service):
    assert service.monthly_flows() == []
