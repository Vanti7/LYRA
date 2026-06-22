"""Dépendances FastAPI.

Fournissent les services métier aux routers. Centralisées ici pour pouvoir les
surcharger facilement en test (`app.dependency_overrides`) ou, plus tard,
injecter une session/connexion par utilisateur (multi-user PostgreSQL).
"""

from backend.services.bank_service import BankService
from backend.services.budget_service import BudgetService


def get_budget_service() -> BudgetService:
    return BudgetService()


def get_bank_service() -> BankService:
    return BankService()
