"""Routes budget : transactions, synthèse, épargne.

Consomment `BudgetService` (Python pur extrait en Phase 0). Aucun SQL ni Qt ici.
"""

from typing import List

from fastapi import APIRouter, Depends, status

from fastapi import HTTPException

from api.deps import get_budget_service
from api.schemas import (
    RecategorizeResult,
    Savings,
    Summary,
    TransactionCategoryIn,
    TransactionIn,
    TransactionOut,
)
from backend.services.budget_service import BudgetService

router = APIRouter(prefix="/api", tags=["budget"])


def _summary(service: BudgetService) -> Summary:
    return Summary(
        total_income=service.get_total_income(),
        total_expenses=service.get_total_expenses(),
        balance=service.get_balance(),
        total_savings=service.get_total_savings(),
    )


@router.get("/transactions", response_model=List[TransactionOut])
def list_transactions(service: BudgetService = Depends(get_budget_service)):
    return service.load_transactions()


@router.post(
    "/transactions",
    response_model=Summary,
    status_code=status.HTTP_201_CREATED,
)
def create_transaction(
    payload: TransactionIn,
    service: BudgetService = Depends(get_budget_service),
):
    if payload.type == "income":
        service.add_income(payload.label, payload.amount, payload.category, payload.date)
    else:
        service.add_expense(payload.label, payload.amount, payload.category, payload.date)
    return _summary(service)


@router.patch("/transactions/{tx_id}/category", response_model=RecategorizeResult)
def set_transaction_category(
    tx_id: int,
    payload: TransactionCategoryIn,
    service: BudgetService = Depends(get_budget_service),
):
    updated = service.set_transaction_category(
        tx_id, payload.category, payload.apply_to_all_same_label
    )
    if updated == 0:
        raise HTTPException(status_code=404, detail="Transaction introuvable")
    return {"updated": updated}


@router.post("/transactions/recategorize", response_model=RecategorizeResult)
def recategorize(service: BudgetService = Depends(get_budget_service)):
    return {"updated": service.recategorize_uncategorized()}


@router.get("/summary", response_model=Summary)
def get_summary(service: BudgetService = Depends(get_budget_service)):
    return _summary(service)


@router.get("/savings", response_model=Savings)
def get_savings(service: BudgetService = Depends(get_budget_service)):
    return service.get_savings()
