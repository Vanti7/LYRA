"""Tests d'isolation multi-utilisateur (le maillon sécurité du cloisonnement).

Vérifient qu'un utilisateur ne voit ni ne modifie jamais les données d'un autre,
que les unicités sont bien *par utilisateur*, et que les routes métier exigent
une session.

Deux `TestClient` sur la même app partagent la base mais ont chacun leur propre
cookie de session (jar séparé) → ils incarnent deux utilisateurs distincts.
"""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def app(tmp_path, monkeypatch):
    import backend.db as db

    monkeypatch.setattr(db, "DB_FILE", str(tmp_path / "iso_test.db"))
    from api.main import create_app

    return create_app()


def _register(app, email):
    c = TestClient(app)
    r = c.post(
        "/api/auth/register",
        json={"email": email, "password": "motdepasse1", "display_name": email},
    )
    assert r.status_code == 201
    return c


@pytest.fixture
def alice_bob(app):
    # Le lifespan (création du schéma) se déclenche au premier TestClient utilisé
    # comme context manager ; ici register suffit car create_app() + requête
    # initialisent la base via la dépendance. On ouvre donc un client de
    # « réchauffe » pour garantir le lifespan.
    with TestClient(app):
        pass
    return _register(app, "alice@lyra.app"), _register(app, "bob@lyra.app")


def test_transactions_are_isolated(alice_bob):
    alice, bob = alice_bob
    alice.post("/api/transactions", json={"type": "expense", "label": "Resto Alice",
                                          "amount": 40.0, "category": "Alimentation", "date": "2026-06-01"})
    bob.post("/api/transactions", json={"type": "expense", "label": "Resto Bob",
                                        "amount": 99.0, "category": "Alimentation", "date": "2026-06-01"})

    a_labels = {t["label"] for t in alice.get("/api/transactions").json()}
    b_labels = {t["label"] for t in bob.get("/api/transactions").json()}
    assert a_labels == {"Resto Alice"}
    assert b_labels == {"Resto Bob"}

    # Synthèse cloisonnée.
    assert alice.get("/api/summary").json()["total_expenses"] == 40.0
    assert bob.get("/api/summary").json()["total_expenses"] == 99.0


def test_cannot_edit_other_users_transaction(alice_bob):
    alice, bob = alice_bob
    bob.post("/api/transactions", json={"type": "expense", "label": "Bob secret",
                                        "amount": 10.0, "category": "Alimentation", "date": "2026-06-02"})
    bob_tx_id = bob.get("/api/transactions").json()[0]["id"]

    # Alice tente de recatégoriser la transaction de Bob -> introuvable pour elle.
    r = alice.patch(f"/api/transactions/{bob_tx_id}/category", json={"category": "Loisirs"})
    assert r.status_code == 404

    # La transaction de Bob est intacte.
    assert bob.get("/api/transactions").json()[0]["category"] == "Alimentation"


def test_category_name_unique_per_user_not_global(alice_bob):
    alice, bob = alice_bob
    # Alice crée une catégorie ; Bob peut créer le MÊME nom sans conflit.
    assert alice.post("/api/categories", json={"name": "Voyages", "type": "depense"}).status_code == 201
    assert bob.post("/api/categories", json={"name": "Voyages", "type": "depense"}).status_code == 201

    # Mais un doublon chez le même utilisateur reste rejeté.
    assert alice.post("/api/categories", json={"name": "Voyages", "type": "depense"}).status_code == 409

    # Bob ne voit pas la catégorie d'Alice par id (ids distincts, listes séparées).
    a_voyages = next(c for c in alice.get("/api/categories").json() if c["name"] == "Voyages")
    b_voyages = next(c for c in bob.get("/api/categories").json() if c["name"] == "Voyages")
    assert a_voyages["id"] != b_voyages["id"]


def test_budget_upsert_does_not_clobber_other_user(alice_bob):
    alice, bob = alice_bob
    alice.put("/api/budgets/Alimentation", json={"amount": 400.0})
    bob.put("/api/budgets/Alimentation", json={"amount": 200.0})

    a = {x["category"]: x["amount"] for x in alice.get("/api/budgets").json()}
    b = {x["category"]: x["amount"] for x in bob.get("/api/budgets").json()}
    assert a == {"Alimentation": 400.0}
    assert b == {"Alimentation": 200.0}


def test_income_shift_setting_is_per_user(alice_bob):
    alice, bob = alice_bob
    alice.put("/api/budgets/settings", json={"income_shift_day": 10})
    assert alice.get("/api/budgets/settings").json()["income_shift_day"] == 10
    # Bob garde le défaut.
    assert bob.get("/api/budgets/settings").json()["income_shift_day"] == 25


def test_routes_require_authentication(app):
    anon = TestClient(app)
    for path in ("/api/transactions", "/api/summary", "/api/accounts",
                 "/api/budgets", "/api/categories", "/api/analysis/expenses-by-category",
                 "/api/imports/sources"):
        assert anon.get(path).status_code == 401, path
    # /me anonyme aussi.
    assert anon.get("/api/auth/me").status_code == 401
    # health reste public.
    assert anon.get("/api/health").status_code == 200
