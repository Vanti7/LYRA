"""Routes de gestion des catégories (CRUD).

S'appuient sur `backend.categories` (fonctions pures déjà existantes). La table
`categories` impose un nom unique : les doublons remontent en 409.
"""

import sqlite3
from typing import List, Optional

from fastapi import APIRouter, HTTPException, status

from api.schemas import Category, CategoryIn
from backend import categories as cat

router = APIRouter(prefix="/api/categories", tags=["categories"])


def _list(type_: Optional[str] = None) -> List[dict]:
    return [{"id": r["id"], "name": r["name"], "type": r["type"]} for r in cat.get_categories(type_)]


@router.get("", response_model=List[Category])
def list_categories(type: Optional[str] = None):
    return _list(type)


@router.post("", response_model=Category, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryIn):
    name = payload.name.strip()
    try:
        cat.add_category(name, payload.type)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Cette catégorie existe déjà")
    created = next((c for c in _list() if c["name"] == name), None)
    if created is None:
        raise HTTPException(status_code=500, detail="Création de la catégorie échouée")
    return created


@router.patch("/{category_id}", response_model=Category)
def update_category(category_id: int, payload: CategoryIn):
    try:
        cat.update_category(category_id, payload.name.strip(), payload.type)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ce nom de catégorie est déjà utilisé")
    updated = next((c for c in _list() if c["id"] == category_id), None)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Catégorie introuvable")
    return updated


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int):
    cat.delete_category(category_id)
