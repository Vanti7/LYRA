"""Routes des budgets (enveloppes mensuelles + report)."""

from typing import List

from fastapi import APIRouter, Depends, Query, status

from api.deps import get_budget_plan_service
from api.schemas import (
    AssignmentIn,
    AssignmentItem,
    BudgetIn,
    BudgetItem,
    BudgetReport,
    BudgetSettings,
    BudgetSettingsIn,
    RecurringIn,
    RolloverIn,
)
from backend.services.budget_plan_service import BudgetPlanService

router = APIRouter(prefix="/api/budgets", tags=["budgets"])


@router.get("", response_model=List[BudgetItem])
def list_budgets(service: BudgetPlanService = Depends(get_budget_plan_service)):
    return service.list_budgets()


@router.get("/report", response_model=BudgetReport)
def budget_report(
    month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    service: BudgetPlanService = Depends(get_budget_plan_service),
):
    return service.report(month)


@router.get("/settings", response_model=BudgetSettings)
def get_settings(service: BudgetPlanService = Depends(get_budget_plan_service)):
    return {"income_shift_day": service.get_income_shift_day()}


@router.put("/settings", response_model=BudgetSettings)
def set_settings(
    payload: BudgetSettingsIn,
    service: BudgetPlanService = Depends(get_budget_plan_service),
):
    return service.set_income_shift_day(payload.income_shift_day)


@router.get("/assignments", response_model=List[AssignmentItem])
def list_assignments(
    month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    service: BudgetPlanService = Depends(get_budget_plan_service),
):
    return service.list_assignments(month)


@router.put("/assignments/{category}", response_model=AssignmentItem)
def set_assignment(
    category: str,
    payload: AssignmentIn,
    month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    service: BudgetPlanService = Depends(get_budget_plan_service),
):
    return service.set_assignment(category, month, payload.amount)


@router.delete("/assignments/{category}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assignment(
    category: str,
    month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    service: BudgetPlanService = Depends(get_budget_plan_service),
):
    service.delete_assignment(category, month)


@router.put("/{category}/rollover", response_model=BudgetItem)
def set_rollover(
    category: str,
    payload: RolloverIn,
    service: BudgetPlanService = Depends(get_budget_plan_service),
):
    return service.set_rollover(category, payload.enabled)


@router.put("/{category}/recurring", response_model=BudgetItem)
def set_recurring(
    category: str,
    payload: RecurringIn,
    month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    service: BudgetPlanService = Depends(get_budget_plan_service),
):
    # `month` sert d'ancrage à l'activation ; None désactive la récurrence.
    return service.set_recurring(category, month if payload.enabled else None)


@router.put("/{category}", response_model=BudgetItem)
def set_budget(
    category: str,
    payload: BudgetIn,
    service: BudgetPlanService = Depends(get_budget_plan_service),
):
    return service.set_budget(category, payload.amount, payload.rollover)


@router.delete("/{category}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(category: str, service: BudgetPlanService = Depends(get_budget_plan_service)):
    service.delete_budget(category)
