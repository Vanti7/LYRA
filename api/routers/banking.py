"""Routes bancaires (GoCardless).

Consomment `BankService` (async, extrait en Phase 0). Les endpoints sont async :
ils awaitent directement le service, sans event loop Qt.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status

from api.deps import get_bank_service
from api.schemas import Bank
from backend.services.bank_service import BankService

router = APIRouter(prefix="/api/banking", tags=["banking"])


@router.get("/institutions", response_model=List[Bank])
async def list_institutions(
    country: str = "France",
    service: BankService = Depends(get_bank_service),
):
    if not service.has_access_token():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GOCARDLESS_ACCESS_TOKEN non configuré",
        )
    return await service.list_banks(country)
