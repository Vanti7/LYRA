"""Routes des comptes — vue d'agrégation (patrimoine multi-comptes)."""

from fastapi import APIRouter, Depends

from api.deps import get_account_service
from api.schemas import AccountsOverview
from backend.services.account_service import AccountService

router = APIRouter(prefix="/api/accounts", tags=["accounts"])


@router.get("", response_model=AccountsOverview)
def list_accounts(service: AccountService = Depends(get_account_service)):
    return service.overview()
