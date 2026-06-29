"""Tests de l'API FastAPI (scaffold Phase 1).

Le fixture redirige toute la couche données vers une base SQLite temporaire
(via `backend.db.DB_FILE`), de sorte qu'aucun test ne touche `budget.db`.
Le client TestClient déclenche le lifespan, qui crée le schéma sur la base temp.
"""

import pytest
from fastapi.testclient import TestClient

from api.deps import get_bank_service
from backend.services.bank_service import BankService


@pytest.fixture
def client(tmp_path, monkeypatch):
    import backend.db as db

    monkeypatch.setattr(db, "DB_FILE", str(tmp_path / "api_test.db"))
    from api.main import create_app

    app = create_app()
    with TestClient(app) as c:
        # Toutes les routes métier exigent une session : on inscrit/connecte un
        # utilisateur de test (le cookie httpOnly est conservé par le client).
        # L'inscription sème aussi ses catégories par défaut.
        r = c.post(
            "/api/auth/register",
            json={"email": "test@lyra.app", "password": "motdepasse1", "display_name": "Test"},
        )
        assert r.status_code == 201
        yield c


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_create_and_list_transactions(client):
    r = client.post(
        "/api/transactions",
        json={"type": "income", "label": "Salaire", "amount": 2000.0,
              "category": "Salaire", "date": "2026-06-01"},
    )
    assert r.status_code == 201
    assert r.json()["total_income"] == 2000.0

    r = client.post(
        "/api/transactions",
        json={"type": "expense", "label": "Courses", "amount": 150.0,
              "category": "Alimentation", "date": "2026-06-02"},
    )
    assert r.status_code == 201
    assert r.json()["balance"] == 1850.0

    r = client.get("/api/transactions")
    assert r.status_code == 200
    assert {t["label"] for t in r.json()} == {"Salaire", "Courses"}


def test_summary_endpoint(client):
    client.post(
        "/api/transactions",
        json={"type": "income", "label": "X", "amount": 100.0, "category": "Salaire"},
    )
    r = client.get("/api/summary")
    assert r.status_code == 200
    assert r.json()["total_income"] == 100.0


def test_savings_default(client):
    r = client.get("/api/savings")
    assert r.status_code == 200
    assert r.json()["amount"] == 0


def test_validation_rejects_non_positive_amount(client):
    r = client.post(
        "/api/transactions",
        json={"type": "income", "label": "X", "amount": -5, "category": "Salaire"},
    )
    assert r.status_code == 422


def test_analysis_expenses_by_category(client):
    client.post(
        "/api/transactions",
        json={"type": "expense", "label": "Courses", "amount": 100.0,
              "category": "Alimentation", "date": "2026-06-01"},
    )
    r = client.get("/api/analysis/expenses-by-category")
    assert r.status_code == 200
    assert r.json()[0]["category"] == "Alimentation"


def test_analysis_monthly_flows(client):
    client.post(
        "/api/transactions",
        json={"type": "income", "label": "Salaire", "amount": 2000.0,
              "category": "Salaire", "date": "2026-06-01"},
    )
    r = client.get("/api/analysis/monthly-flows?months=12")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_categories_crud(client):
    r = client.get("/api/categories")
    assert r.status_code == 200
    assert len(r.json()) > 0  # défauts semés au démarrage

    r = client.post("/api/categories", json={"name": "TestCat", "type": "depense"})
    assert r.status_code == 201
    cid = r.json()["id"]
    assert r.json()["name"] == "TestCat"

    # doublon -> 409
    r = client.post("/api/categories", json={"name": "TestCat", "type": "depense"})
    assert r.status_code == 409

    # update
    r = client.patch(f"/api/categories/{cid}", json={"name": "TestCat2", "type": "revenu"})
    assert r.status_code == 200
    assert r.json()["name"] == "TestCat2"

    # filtre par type
    r = client.get("/api/categories?type=revenu")
    assert any(c["name"] == "TestCat2" for c in r.json())

    # delete
    r = client.delete(f"/api/categories/{cid}")
    assert r.status_code == 204


def test_accounts_overview(client):
    client.post(
        "/api/transactions",
        json={"type": "income", "label": "Salaire", "amount": 1000.0,
              "category": "Salaire", "date": "2026-06-01"},
    )
    r = client.get("/api/accounts")
    assert r.status_code == 200
    body = r.json()
    assert "total_balance" in body
    assert "accounts" in body
    assert body["accounts"][0]["name"] == "Compte principal"


def test_import_sources(client):
    r = client.get("/api/imports/sources")
    assert r.status_code == 200
    assert any(s["source"] == "boursorama" for s in r.json())


def test_import_upload_revolut(client):
    csv = (
        "Type,Product,Started Date,Completed Date,Description,Amount,Fee,Currency,State,Balance\n"
        "CARD_PAYMENT,Current,2026-06-01 10:00:00,2026-06-01 10:00:00,Carrefour,-23.50,0.00,EUR,COMPLETED,1976.50\n"
    )
    r = client.post(
        "/api/imports",
        data={"source": "revolut"},
        files={"file": ("revolut.csv", csv, "text/csv")},
    )
    assert r.status_code == 200
    assert r.json()["imported"] == 1
    accounts = client.get("/api/accounts").json()["accounts"]
    assert any(a["bank"] == "Revolut" for a in accounts)


def test_import_into_existing_account(client):
    csv = (
        "Type,Product,Started Date,Completed Date,Description,Amount,Fee,Currency,State,Balance\n"
        "CARD_PAYMENT,Current,2026-06-01 10:00:00,2026-06-01 10:00:00,Carrefour,-23.50,0.00,EUR,COMPLETED,1976.50\n"
    )
    r = client.post(
        "/api/imports",
        data={"source": "revolut", "account": "40953954", "bank": "BoursoBank"},
        files={"file": ("revolut.csv", csv, "text/csv")},
    )
    assert r.status_code == 200
    accounts = client.get("/api/accounts").json()["accounts"]
    # Rattaché au compte cible (BoursoBank/40953954), pas à un compte Revolut.
    assert any(a["bank"] == "BoursoBank" and a["account"] == "40953954" for a in accounts)
    assert not any(a["bank"] == "Revolut" for a in accounts)


def test_import_bad_source(client):
    r = client.post(
        "/api/imports",
        data={"source": "inconnue"},
        files={"file": ("x.csv", "a,b\n1,2\n", "text/csv")},
    )
    assert r.status_code == 400


def test_budgets_crud(client):
    assert client.get("/api/budgets").json() == []

    r = client.put("/api/budgets/Alimentation", json={"amount": 400.0})
    assert r.status_code == 200
    assert r.json() == {"category": "Alimentation", "amount": 400.0, "rollover": True, "recurring": False}

    # upsert (rollover conservé)
    client.put("/api/budgets/Alimentation", json={"amount": 450.0})
    assert client.get("/api/budgets").json() == [
        {"category": "Alimentation", "amount": 450.0, "rollover": True, "recurring": False}
    ]

    # montant invalide
    assert client.put("/api/budgets/X", json={"amount": -1}).status_code == 422

    # delete
    assert client.delete("/api/budgets/Alimentation").status_code == 204
    assert client.get("/api/budgets").json() == []


def test_budget_report_with_carryover(client):
    # Mai : 200 assignés, 150 dépensés -> +50 reportés sur juin.
    client.put("/api/budgets/assignments/Courses?month=2026-05", json={"amount": 200.0})
    client.post(
        "/api/transactions",
        json={"type": "expense", "label": "Courses", "amount": 150.0,
              "category": "Courses", "date": "2026-05-10"},
    )
    # Juin : revenus + assignation + dépense.
    client.put("/api/budgets/assignments/Courses?month=2026-06", json={"amount": 200.0})
    client.post(
        "/api/transactions",
        json={"type": "income", "label": "Salaire", "amount": 2000.0,
              "category": "Salaire", "date": "2026-06-01"},
    )
    client.post(
        "/api/transactions",
        json={"type": "expense", "label": "Courses", "amount": 100.0,
              "category": "Courses", "date": "2026-06-10"},
    )

    rep = client.get("/api/budgets/report?month=2026-06").json()
    assert rep["income"] == 2000.0
    assert rep["to_assign"] == 1800.0
    row = next(r for r in rep["categories"] if r["category"] == "Courses")
    assert row["carryover"] == 50.0
    assert row["assigned"] == 200.0
    assert row["spent"] == 100.0
    assert row["available"] == 150.0

    # Toggle report off -> plus de carryover.
    client.put("/api/budgets/Courses/rollover", json={"enabled": False})
    rep = client.get("/api/budgets/report?month=2026-06").json()
    row = next(r for r in rep["categories"] if r["category"] == "Courses")
    assert row["carryover"] == 0.0
    assert row["available"] == 100.0

    # Mois invalide rejeté.
    assert client.get("/api/budgets/report?month=2026").status_code == 422


def test_budget_income_shift_setting(client):
    # Défaut 25 : salaire reçu le 29 mai finance juin.
    assert client.get("/api/budgets/settings").json() == {"income_shift_day": 25}
    client.post(
        "/api/transactions",
        json={"type": "income", "label": "Salaire", "amount": 2000.0,
              "category": "Salaire", "date": "2026-05-29"},
    )
    assert client.get("/api/budgets/report?month=2026-06").json()["income"] == 2000.0
    assert client.get("/api/budgets/report?month=2026-05").json()["income"] == 0.0

    # Désactivation -> rattachement calendaire.
    r = client.put("/api/budgets/settings", json={"income_shift_day": 0})
    assert r.status_code == 200 and r.json() == {"income_shift_day": 0}
    assert client.get("/api/budgets/report?month=2026-05").json()["income"] == 2000.0

    # Valeur hors bornes rejetée.
    assert client.put("/api/budgets/settings", json={"income_shift_day": 40}).status_code == 422


def test_budget_recurring_endpoint(client):
    client.put("/api/budgets/Loisirs", json={"amount": 80.0})
    r = client.put("/api/budgets/Loisirs/recurring?month=2026-06", json={"enabled": True})
    assert r.status_code == 200
    assert r.json()["recurring"] is True

    # Récurrente -> modèle auto-assigné en juin sans assignation explicite.
    rep = client.get("/api/budgets/report?month=2026-06").json()
    row = next(r for r in rep["categories"] if r["category"] == "Loisirs")
    assert row["assigned"] == 80.0
    assert rep["assigned"] == 80.0  # compte dans le total assigné

    # Désactivation.
    client.put("/api/budgets/Loisirs/recurring?month=2026-06", json={"enabled": False})
    rep = client.get("/api/budgets/report?month=2026-06").json()
    row = next(r for r in rep["categories"] if r["category"] == "Loisirs")
    assert row["assigned"] == 0.0


def test_transaction_recategorize_and_edit(client):
    client.post("/api/transactions", json={"type": "income", "label": "VIR SEPA CYLLENE ITS",
                                            "amount": 2000.0, "category": "Non catégorisé", "date": "2026-06-01"})
    client.post("/api/transactions", json={"type": "expense", "label": "Bar du coin",
                                            "amount": 12.0, "category": "Non catégorisé", "date": "2026-06-02"})

    # Re-run des règles : seul le salaire est reconnu.
    assert client.post("/api/transactions/recategorize").json() == {"updated": 1}
    txs = {t["label"]: t["category"] for t in client.get("/api/transactions").json()}
    assert txs["VIR SEPA CYLLENE ITS"] == "Salaire"
    assert txs["Bar du coin"] == "Non catégorisé"

    # Édition manuelle de la ligne restante.
    bar_id = next(t["id"] for t in client.get("/api/transactions").json() if t["label"] == "Bar du coin")
    r = client.patch(f"/api/transactions/{bar_id}/category", json={"category": "Sorties"})
    assert r.status_code == 200 and r.json() == {"updated": 1}
    assert client.patch("/api/transactions/99999/category", json={"category": "Sorties"}).status_code == 404


def test_banking_requires_token(client, monkeypatch):
    monkeypatch.delenv("GOCARDLESS_ACCESS_TOKEN", raising=False)
    r = client.get("/api/banking/institutions?country=France")
    assert r.status_code == 503


def test_banking_lists_with_injected_service(client, monkeypatch):
    monkeypatch.setenv("GOCARDLESS_ACCESS_TOKEN", "tok")

    class FakeAPI:
        async def get_available_banks(self, country):
            return [{"id": "b1", "name": "Banque Test", "logo": "", "bic": None}]

    client.app.dependency_overrides[get_bank_service] = lambda: BankService(api=FakeAPI())
    try:
        r = client.get("/api/banking/institutions?country=France")
        assert r.status_code == 200
        assert r.json()[0]["name"] == "Banque Test"
    finally:
        client.app.dependency_overrides.clear()
