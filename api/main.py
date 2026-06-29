"""Application FastAPI LYRA (scaffold — début Phase 1 de la migration web).

Expose le backend Python existant via une API REST consommable par le futur
front React. Lancer en dev :

    uvicorn api.main:app --reload

Doc interactive auto sur http://localhost:8000/docs
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers import accounts, analysis, auth, banking, budgets, categories, imports, transactions
from backend.categories import create_categories_table
from backend.db import init_db

# Origines autorisées pour le front (Vite dev par défaut). À durcir en prod.
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Garantit l'existence du schéma au démarrage (idempotent).
    init_db()
    create_categories_table()
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="LYRA API", version="0.1.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health", tags=["meta"])
    def health():
        return {"status": "ok"}

    app.include_router(auth.router)
    app.include_router(transactions.router)
    app.include_router(banking.router)
    app.include_router(analysis.router)
    app.include_router(categories.router)
    app.include_router(accounts.router)
    app.include_router(imports.router)
    app.include_router(budgets.router)
    return app


app = create_app()
