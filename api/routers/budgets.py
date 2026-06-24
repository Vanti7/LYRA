"""Routes des budgets (plafonds mensuels par catégorie)."""

from typing import List

from fastapi import APIRouter, Depends, status

from api.deps import get_budget_plan_service
from api.schemas import BudgetIn, BudgetItem
from backend.services.budget_plan_service import BudgetPlanService

router = APIRouter(prefix="/api/budgets", tags=["budgets"])


@router.get("", response_model=List[BudgetItem])
def list_budgets(service: BudgetPlanService = Depends(get_budget_plan_service)):
    return service.list_budgets()


@router.put("/{category}", response_model=BudgetItem)
def set_budget(
    category: str,
    payload: BudgetIn,
    service: BudgetPlanService = Depends(get_budget_plan_service),
):
    return service.set_budget(category, payload.amount)


@router.delete("/{category}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(category: str, service: BudgetPlanService = Depends(get_budget_plan_service)):
    service.delete_budget(category)
