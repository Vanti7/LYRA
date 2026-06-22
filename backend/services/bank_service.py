"""Service bancaire — orchestration GoCardless, sans dépendance à Qt.

Extrait de `backend.BankManager` (Phase 0 de la migration web, cf
`docs/MIGRATION_WEB.md`). Les méthodes sont des **coroutines async-natives**,
directement awaitables par les futurs routers FastAPI (plus besoin du hack
`run_until_complete` propre à Qt). Le wrapper Qt `BankManager` les exécute via
son event loop et conserve modèles QML, signaux et état d'UI.

L'import de `GoCardlessAPI` est paresseux (dans `__init__`) pour que ce module
— et notamment `resolve_country_code` ou l'injection d'un faux client en test —
ne tire pas aiohttp tant qu'on ne crée pas le vrai client.
"""

import os
from datetime import datetime
from typing import Any, Dict, List, Optional

# Mapping nom de pays (libellés UI en français) -> code ISO 3166-1 alpha-2
# attendu par GoCardless.
COUNTRY_CODES = {
    "France": "FR", "Allemagne": "DE", "Espagne": "ES", "Italie": "IT",
    "Pays-Bas": "NL", "Belgique": "BE", "Autriche": "AT", "Finlande": "FI",
    "Norvège": "NO", "Suède": "SE", "Danemark": "DK", "Portugal": "PT",
    "Pologne": "PL", "République Tchèque": "CZ", "Hongrie": "HU",
    "Slovaquie": "SK", "Slovénie": "SI", "Estonie": "EE", "Lettonie": "LV",
    "Lituanie": "LT", "Malte": "MT", "Chypre": "CY", "Luxembourg": "LU",
    "Irlande": "IE", "Royaume-Uni": "GB",
}
DEFAULT_COUNTRY_CODE = "FR"
DEFAULT_REDIRECT_URI = "http://localhost:8080/callback"


def resolve_country_code(country: str) -> str:
    """Convertit un nom de pays (ou un code déjà ISO) en code ISO alpha-2.

    Tolère les libellés UI ("France"), un code déjà fourni ("FR"/"de"), et
    retombe sur la France par défaut pour toute valeur inconnue ou vide.
    """
    if not country:
        return DEFAULT_COUNTRY_CODE
    if country in COUNTRY_CODES:
        return COUNTRY_CODES[country]
    if len(country) == 2 and country.isalpha():
        return country.upper()
    return DEFAULT_COUNTRY_CODE


class BankService:
    """Orchestration des opérations bancaires GoCardless (async, sans Qt)."""

    def __init__(self, api: Optional[Any] = None):
        # Le vrai client GoCardless n'est instancié qu'au premier usage réel
        # (cf _get_api) : construire un BankService ou appeler has_access_token
        # ne tire donc pas aiohttp. Pratique pour l'injection FastAPI et le test.
        self._api = api

    def _get_api(self):
        if self._api is None:
            from backend.banking.api.gocardless import GoCardlessAPI
            self._api = GoCardlessAPI()
        return self._api

    def has_access_token(self) -> bool:
        """True si un token GoCardless est configuré dans l'environnement."""
        return bool(os.getenv("GOCARDLESS_ACCESS_TOKEN"))

    async def list_banks(self, country: str) -> List[Dict[str, Any]]:
        """Banques disponibles pour un pays (nom FR ou code ISO)."""
        return await self._get_api().get_available_banks(resolve_country_code(country))

    async def connect(
        self,
        institution_id: str,
        bank_name: str,
        redirect_uri: str = DEFAULT_REDIRECT_URI,
    ) -> bool:
        """Lance la connexion GoCardless (création de réquisition + auth web)."""
        credentials = {
            "institution_id": institution_id,
            "bank_name": bank_name,
            "redirect_uri": redirect_uri,
            "agreement": True,
        }
        return await self._get_api().connect(credentials)

    async def list_accounts(self) -> List[Dict[str, Any]]:
        """Comptes de la réquisition courante."""
        return await self._get_api().get_accounts()

    async def import_transactions(
        self,
        accounts: List[Dict[str, Any]],
        start_date: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """Transactions de tous les comptes depuis `start_date`.

        Par défaut, depuis le 1er du mois courant (comportement historique).
        """
        if start_date is None:
            start_date = datetime.now().replace(day=1)
        all_transactions: List[Dict[str, Any]] = []
        for account in accounts:
            txs = await self._get_api().get_transactions(account["id"], start_date=start_date)
            all_transactions.extend(txs)
        return all_transactions
