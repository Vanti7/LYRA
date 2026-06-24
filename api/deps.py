"""Dépendances FastAPI.

Fournissent les services métier aux routers. Centralisées ici pour pouvoir les
surcharger facilement en test (`app.dependency_overrides`) ou, plus tard,
injecter une session/connexion par utilisateur (multi-user PostgreSQL).
"""

from backend.services.account_service import AccountService
from backend.services.analysis_service import AnalysisService
from backend.services.bank_service import BankService
from backend.services.budget_plan_service import BudgetPlanService
from backend.services.budget_service import BudgetService


def get_budget_service() -> BudgetService:
    return BudgetService()


def get_bank_service() -> BankService:
    return BankService()


def get_analysis_service() -> AnalysisService:
    return AnalysisService()


def get_account_service() -> AccountService:
    return AccountService()


def get_budget_plan_service() -> BudgetPlanService:
    return BudgetPlanService()
