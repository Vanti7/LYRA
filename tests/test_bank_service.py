"""Tests du service bancaire (Phase 0 migration web).

On injecte un faux client async (`FakeAPI`) dans `BankService` : aucun appel
réseau, aucune dépendance à aiohttp/GoCardless. Verrouille le mapping pays,
la construction des credentials et l'agrégation des transactions.
"""

import asyncio
from datetime import datetime

from backend.services.bank_service import BankService, resolve_country_code


class FakeAPI:
    """Faux client GoCardless : enregistre les appels et renvoie du canned."""

    def __init__(self):
        self.calls = []

    async def get_available_banks(self, country):
        self.calls.append(("banks", country))
        return [{"id": "b1", "name": "Banque Test"}]

    async def connect(self, credentials):
        self.calls.append(("connect", credentials))
        return True

    async def get_accounts(self):
        self.calls.append(("accounts",))
        return [{"id": "a1", "name": "Compte courant"}]

    async def get_transactions(self, account_id, start_date=None):
        self.calls.append(("transactions", account_id, start_date))
        return [{"id": f"t-{account_id}", "amount": 10.0}]


def test_resolve_country_code_from_name():
    assert resolve_country_code("France") == "FR"
    assert resolve_country_code("Allemagne") == "DE"


def test_resolve_country_code_iso_passthrough():
    assert resolve_country_code("FR") == "FR"
    assert resolve_country_code("de") == "DE"


def test_resolve_country_code_default():
    assert resolve_country_code("Atlantide") == "FR"
    assert resolve_country_code("") == "FR"


def test_list_banks_resolves_country():
    api = FakeAPI()
    service = BankService(api=api)
    banks = asyncio.run(service.list_banks("France"))
    assert banks == [{"id": "b1", "name": "Banque Test"}]
    assert ("banks", "FR") in api.calls


def test_connect_builds_credentials():
    api = FakeAPI()
    service = BankService(api=api)
    ok = asyncio.run(service.connect("inst-1", "Ma Banque"))
    assert ok is True
    kind, creds = api.calls[-1]
    assert kind == "connect"
    assert creds["institution_id"] == "inst-1"
    assert creds["bank_name"] == "Ma Banque"
    assert creds["redirect_uri"].endswith("/callback")
    assert creds["agreement"] is True


def test_import_transactions_aggregates_all_accounts():
    api = FakeAPI()
    service = BankService(api=api)
    accounts = [{"id": "a1"}, {"id": "a2"}]
    txs = asyncio.run(service.import_transactions(accounts))
    assert {t["id"] for t in txs} == {"t-a1", "t-a2"}


def test_import_transactions_defaults_to_month_start():
    api = FakeAPI()
    service = BankService(api=api)
    asyncio.run(service.import_transactions([{"id": "a1"}]))
    kind, account_id, start_date = api.calls[-1]
    assert kind == "transactions"
    assert isinstance(start_date, datetime)
    assert start_date.day == 1


def test_has_access_token(monkeypatch):
    service = BankService(api=FakeAPI())
    monkeypatch.delenv("GOCARDLESS_ACCESS_TOKEN", raising=False)
    assert service.has_access_token() is False
    monkeypatch.setenv("GOCARDLESS_ACCESS_TOKEN", "xyz")
    assert service.has_access_token() is True
