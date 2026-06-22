"""Routes budget : transactions, synthèse, épargne.

Consomment `BudgetService` (Python pur extrait en Phase 0). Aucun SQL ni Qt ici.
"""

from typing import List

from fastapi import APIRouter, Depends, status

from api.deps import get_budget_service
from api.schemas import Savings, Summary, TransactionIn, TransactionOut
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


@router.get("/summary", response_model=Summary)
def get_summary(service: BudgetService = Depends(get_budget_service)):
    return _summary(service)


@router.get("/savings", response_model=Savings)
def get_savings(service: BudgetService = Depends(get_budget_service)):
    return service.get_savings()
