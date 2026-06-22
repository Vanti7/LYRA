"""Routes d'analyse — jeux de données pour les graphiques.

Consomment `AnalysisService` (Python pur). Réservé aux agrégations de
visualisation ; les détecteurs avancés viendront s'ajouter ensuite.
"""

from typing import List

from fastapi import APIRouter, Depends

from api.deps import get_analysis_service
from api.schemas import CategoryAmount, MonthlyFlow
from backend.services.analysis_service import AnalysisService

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


@router.get("/expenses-by-category", response_model=List[CategoryAmount])
def expenses_by_category(service: AnalysisService = Depends(get_analysis_service)):
    return service.expenses_by_category()


@router.get("/monthly-flows", response_model=List[MonthlyFlow])
def monthly_flows(months: int = 6, service: AnalysisService = Depends(get_analysis_service)):
    return service.monthly_flows(months)
