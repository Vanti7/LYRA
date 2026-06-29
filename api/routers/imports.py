"""Routes d'import de relevés bancaires (upload).

Reçoit un fichier (.csv/.xlsx) + une `source` (banque), l'écrit en temporaire,
le passe à l'importeur générique avec le moteur de règles pour la
catégorisation, et renvoie la synthèse. L'import alimente la table
`transactions` (et donc la vue Comptes).
"""

import os
import tempfile

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

import backend.db as _db
from api.deps import get_current_user
from api.schemas import ImportResult, ImportSource
from backend.importers import statement_importer as si

router = APIRouter(prefix="/api/imports", tags=["imports"])

ACCEPTED_SUFFIXES = (".csv", ".xlsx", ".xls")


@router.get("/sources", response_model=list[ImportSource])
def import_sources(user: dict = Depends(get_current_user)):
    """Banques/formats supportés (pour le sélecteur de l'écran d'import)."""
    return si.list_sources()


@router.post("", response_model=ImportResult)
async def import_statement_endpoint(
    source: str = Form(...),
    file: UploadFile = File(...),
    account: str = Form(None),
    bank: str = Form(None),
    user: dict = Depends(get_current_user),
):
    valid = {s["source"] for s in si.list_sources()}
    if source not in valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Source inconnue : {source}")

    suffix = os.path.splitext(file.filename or "")[1].lower() or ".csv"
    if suffix not in ACCEPTED_SUFFIXES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formats acceptés : .csv, .xlsx",
        )

    content = await file.read()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Catégorisation par règles ; si le YAML est introuvable, on importe
        # quand même (tout en "Non catégorisé") plutôt que d'échouer.
        try:
            from backend.categorization.rules_engine import RulesEngine
            categorizer = RulesEngine()
        except Exception:
            categorizer = None

        try:
            # db_path lu au moment de l'appel -> respecte un éventuel override
            # (tests) tout en visant budget.db en production.
            resume = si.import_statement(
                tmp_path, source=source, db_path=_db.DB_FILE, categorizer=categorizer,
                account=(account or None), bank=(bank or None), user_id=user["id"],
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Échec de l'import : {e}",
            )
    finally:
        os.unlink(tmp_path)

    return resume
