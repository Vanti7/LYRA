"""Dépendances FastAPI.

Fournissent les services métier aux routers. Centralisées ici pour pouvoir les
surcharger facilement en test (`app.dependency_overrides`) ou, plus tard,
injecter une session/connexion par utilisateur (multi-user PostgreSQL).
"""

from fastapi import Cookie, Depends, HTTPException, status

from backend.services.account_service import AccountService
from backend.services.analysis_service import AnalysisService
from backend.services.auth_service import AuthService
from backend.services.bank_service import BankService
from backend.services.budget_plan_service import BudgetPlanService
from backend.services.budget_service import BudgetService

# Nom du cookie de session httpOnly.
SESSION_COOKIE = "lyra_session"


def get_auth_service() -> AuthService:
    return AuthService()


def get_current_user(
    lyra_session: str | None = Cookie(default=None),
    auth: AuthService = Depends(get_auth_service),
) -> dict:
    """Utilisateur courant résolu depuis le cookie de session. 401 sinon.

    À injecter dans toute route protégée. Le cloisonnement des services par
    `user["id"]` viendra au commit 3.
    """
    user = auth.get_user_by_token(lyra_session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Non authentifié",
        )
    return user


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
