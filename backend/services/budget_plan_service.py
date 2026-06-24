"""Service des budgets (plafonds mensuels par catégorie).

Python pur, connexion injectable. Stocke un montant budgété par catégorie
(table `budgets`, créée par `backend/db.py::init_db`). Le suivi (dépensé vs
budget, restant, reste à vivre, à assigner) est calculé côté front à partir
des transactions de la période — ce service ne gère que les plafonds.
"""

from backend.db import get_connection


class BudgetPlanService:
    def __init__(self, connection_factory=get_connection):
        self._connect = connection_factory

    def list_budgets(self):
        """Liste des budgets définis (catégorie -> montant mensuel)."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute("SELECT category, amount FROM budgets ORDER BY category")
            return [{"category": r["category"], "amount": float(r["amount"])} for r in c.fetchall()]
        finally:
            conn.close()

    def set_budget(self, category, amount):
        """Définit (ou met à jour) le budget mensuel d'une catégorie."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                """
                INSERT INTO budgets (category, amount) VALUES (?, ?)
                ON CONFLICT(category) DO UPDATE SET amount = excluded.amount,
                                                    updated_at = CURRENT_TIMESTAMP
                """,
                (category, amount),
            )
            conn.commit()
        finally:
            conn.close()
        return {"category": category, "amount": float(amount)}

    def delete_budget(self, category):
        """Supprime le budget d'une catégorie."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute("DELETE FROM budgets WHERE category = ?", (category,))
            conn.commit()
        finally:
            conn.close()
