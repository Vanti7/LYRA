"""Tests du service des budgets (enveloppes + report mensuel)."""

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
def factory(tmp_path):
    f = _make_factory(str(tmp_path / "b.db"))
    conn = f()
    conn.executescript(
        """
        CREATE TABLE budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            rollover INTEGER NOT NULL DEFAULT 1,
            recurring TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER,
            UNIQUE(category, user_id)
        );
        CREATE TABLE budget_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            month TEXT NOT NULL,
            amount REAL NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER,
            UNIQUE(category, month, user_id)
        );
        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            user_id INTEGER
        );
        CREATE TABLE settings (
            key TEXT NOT NULL,
            value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER,
            UNIQUE(key, user_id)
        );
        """
    )
    conn.commit()
    conn.close()
    return f


UID = 1


@pytest.fixture
def service(factory):
    return BudgetPlanService(UID, connection_factory=factory)


def _expense(factory, date, category, amount):
    conn = factory()
    conn.execute(
        "INSERT INTO transactions (date, type, label, amount, category, user_id) "
        "VALUES (?, 'expense', ?, ?, ?, ?)",
        (date, category, amount, category, UID),
    )
    conn.commit()
    conn.close()


def _income(factory, date, amount):
    conn = factory()
    conn.execute(
        "INSERT INTO transactions (date, type, label, amount, category, user_id) "
        "VALUES (?, 'income', 'Salaire', ?, 'Salaire', ?)",
        (date, amount, UID),
    )
    conn.commit()
    conn.close()


# --- Modèle ----------------------------------------------------------------

def test_set_and_list(service):
    service.set_budget("Alimentation", 400.0)
    service.set_budget("Transports", 150.0)
    b = {x["category"]: x["amount"] for x in service.list_budgets()}
    assert b == {"Alimentation": 400.0, "Transports": 150.0}


def test_set_budget_defaults_rollover_on(service):
    item = service.set_budget("Alimentation", 400.0)
    assert item["rollover"] is True


def test_upsert_preserves_rollover(service):
    service.set_budget("Alimentation", 400.0)
    service.set_rollover("Alimentation", False)
    service.set_budget("Alimentation", 450.0)  # rollover non fourni -> conservé
    item = next(x for x in service.list_budgets() if x["category"] == "Alimentation")
    assert item["amount"] == 450.0
    assert item["rollover"] is False


def test_set_rollover_creates_template(service):
    service.set_rollover("Loisirs", True)
    item = next(x for x in service.list_budgets() if x["category"] == "Loisirs")
    assert item["rollover"] is True


def test_delete_removes_template_and_assignments(service):
    service.set_assignment("Loisirs", "2026-06", 200.0)
    service.delete_budget("Loisirs")
    assert service.list_budgets() == []
    assert service.list_assignments("2026-06") == []


# --- Assignations ----------------------------------------------------------

def test_set_assignment_upsert(service):
    service.set_assignment("Courses", "2026-06", 200.0)
    service.set_assignment("Courses", "2026-06", 250.0)
    a = service.list_assignments("2026-06")
    assert a == [{"category": "Courses", "amount": 250.0}]


def test_delete_assignment(service):
    service.set_assignment("Courses", "2026-06", 200.0)
    service.delete_assignment("Courses", "2026-06")
    assert service.list_assignments("2026-06") == []


# --- Report (carryover) ----------------------------------------------------

def test_report_basic_available(service, factory):
    service.set_assignment("Courses", "2026-06", 200.0)
    _expense(factory, "2026-06-10", "Courses", 150.0)
    _income(factory, "2026-06-01", 2000.0)
    rep = service.report("2026-06")
    row = next(r for r in rep["categories"] if r["category"] == "Courses")
    assert row["assigned"] == 200.0
    assert row["spent"] == 150.0
    assert row["carryover"] == 0.0
    assert row["available"] == 50.0
    assert rep["income"] == 2000.0
    assert rep["to_assign"] == 1800.0
    assert rep["rest_to_live"] == 1850.0


def test_report_carryover_accumulates(service, factory):
    # Mai : 200 assignés, 150 dépensés -> +50 reportés sur juin.
    service.set_assignment("Courses", "2026-05", 200.0)
    _expense(factory, "2026-05-10", "Courses", 150.0)
    # Juin : 200 assignés -> disponible = 50 (report) + 200 - dépensé.
    service.set_assignment("Courses", "2026-06", 200.0)
    _expense(factory, "2026-06-10", "Courses", 100.0)
    rep = service.report("2026-06")
    row = next(r for r in rep["categories"] if r["category"] == "Courses")
    assert row["carryover"] == 50.0
    assert row["available"] == 50.0 + 200.0 - 100.0


def test_report_overspend_carries_negative(service, factory):
    service.set_assignment("Courses", "2026-05", 100.0)
    _expense(factory, "2026-05-10", "Courses", 180.0)  # dépassement -80
    rep = service.report("2026-06")
    row = next(r for r in rep["categories"] if r["category"] == "Courses")
    assert row["carryover"] == -80.0


def test_report_no_rollover_resets(service, factory):
    service.set_assignment("Loisirs", "2026-05", 100.0)
    service.set_rollover("Loisirs", False)
    _expense(factory, "2026-05-10", "Loisirs", 30.0)  # +70 mais report off
    rep = service.report("2026-06")
    row = next(r for r in rep["categories"] if r["category"] == "Loisirs")
    assert row["carryover"] == 0.0


def test_report_includes_unbudgeted_spending(service, factory):
    _expense(factory, "2026-06-10", "Imprévu", 60.0)
    rep = service.report("2026-06")
    row = next(r for r in rep["categories"] if r["category"] == "Imprévu")
    assert row["assigned"] == 0.0
    assert row["spent"] == 60.0
    assert row["carryover"] == 0.0
    assert row["available"] == -60.0


# --- Récurrence ------------------------------------------------------------

def test_recurring_applies_template_without_assignment(service, factory):
    service.set_budget("Courses", 200.0)
    service.set_recurring("Courses", "2026-06")  # ancrage juin
    _expense(factory, "2026-06-10", "Courses", 120.0)
    rep = service.report("2026-06")
    row = next(r for r in rep["categories"] if r["category"] == "Courses")
    assert row["recurring"] is True
    assert row["assigned"] == 200.0  # modèle auto-assigné
    assert row["available"] == 80.0


def test_recurring_explicit_assignment_overrides(service, factory):
    service.set_budget("Courses", 200.0)
    service.set_recurring("Courses", "2026-06")
    service.set_assignment("Courses", "2026-06", 300.0)  # override
    rep = service.report("2026-06")
    row = next(r for r in rep["categories"] if r["category"] == "Courses")
    assert row["assigned"] == 300.0


def test_recurring_not_retroactive_before_anchor(service, factory):
    service.set_budget("Courses", 200.0)
    service.set_recurring("Courses", "2026-06")  # ancrage juin
    _expense(factory, "2026-05-10", "Courses", 50.0)  # mai < ancrage
    rep = service.report("2026-06")
    row = next(r for r in rep["categories"] if r["category"] == "Courses")
    # Mai : assignation effective 0 (avant l'ancrage), dépense 50 -> report -50.
    assert row["carryover"] == -50.0
    assert row["assigned"] == 200.0


def test_recurring_with_rollover_accumulates_without_activity(service):
    # Sinking fund : 100/mois récurrent, jamais dépensé, ancrage avril.
    service.set_budget("Vacances", 100.0)  # rollover défaut on
    service.set_recurring("Vacances", "2026-04")
    rep = service.report("2026-07")
    row = next(r for r in rep["categories"] if r["category"] == "Vacances")
    # avril+mai+juin reportés (3 * 100) + juillet assigné 100.
    assert row["carryover"] == 300.0
    assert row["assigned"] == 100.0
    assert row["available"] == 400.0


# --- Décalage des revenus (paie de fin de mois) ----------------------------

def test_income_shift_default_is_25(service):
    assert service.get_income_shift_day() == 25


def test_income_end_of_month_counts_next_month(service, factory):
    # Salaire reçu le 29 mai (>= seuil 25) -> finance le budget de juin.
    _income(factory, "2026-05-29", 2000.0)
    assert service.report("2026-06")["income"] == 2000.0
    assert service.report("2026-05")["income"] == 0.0


def test_income_before_threshold_stays_in_month(service, factory):
    _income(factory, "2026-05-10", 2000.0)  # 10 < 25
    assert service.report("2026-05")["income"] == 2000.0
    assert service.report("2026-06")["income"] == 0.0


def test_income_shift_disabled(service, factory):
    service.set_income_shift_day(0)
    _income(factory, "2026-05-29", 2000.0)
    assert service.report("2026-05")["income"] == 2000.0
    assert service.report("2026-06")["income"] == 0.0


def test_set_income_shift_clamped(service):
    assert service.set_income_shift_day(40) == {"income_shift_day": 28}
    assert service.set_income_shift_day(-5) == {"income_shift_day": 0}


def test_recurring_off_clears_anchor(service, factory):
    service.set_budget("Courses", 200.0)
    service.set_recurring("Courses", "2026-06")
    service.set_recurring("Courses", None)  # désactive
    item = next(x for x in service.list_budgets() if x["category"] == "Courses")
    assert item["recurring"] is False
    rep = service.report("2026-06")
    row = next(r for r in rep["categories"] if r["category"] == "Courses")
    assert row["assigned"] == 0.0  # plus d'auto-assignation
