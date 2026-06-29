"""Service d'analyse orienté graphiques — agrégations pour le front.

Python pur (sans Qt), connexion injectable comme `BudgetService`. Fournit les
jeux de données prêts à tracer : répartition des dépenses par catégorie et
flux mensuels revenus/dépenses. Les détecteurs avancés (anomalies, frais,
pics) restent dans `backend.analysis.spending_analyzer`.
"""

from datetime import datetime, timedelta

from backend.db import get_connection


class AnalysisService:
    """Agrégations de transactions pour la visualisation."""

    def __init__(self, user_id, connection_factory=get_connection):
        self._uid = user_id
        self._connect = connection_factory

    def expenses_by_category(self):
        """Total des dépenses par catégorie, du plus gros au plus petit."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                """
                SELECT category, SUM(amount) AS total
                FROM transactions
                WHERE user_id = ? AND type = 'expense'
                GROUP BY category
                ORDER BY total DESC
                """,
                (self._uid,),
            )
            return [{"category": r[0], "total": float(r[1] or 0)} for r in c.fetchall()]
        finally:
            conn.close()

    def monthly_flows(self, months_back=6):
        """Revenus et dépenses agrégés par mois ('YYYY-MM'), ordre chronologique."""
        conn = self._connect()
        try:
            c = conn.cursor()
            cutoff = (datetime.now() - timedelta(days=30 * months_back)).strftime("%Y-%m-%d")
            c.execute(
                """
                SELECT substr(date, 1, 7) AS month,
                       SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) AS income,
                       SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) AS expense
                FROM transactions
                WHERE user_id = ? AND date >= ?
                GROUP BY month
                ORDER BY month
                """,
                (self._uid, cutoff),
            )
            return [
                {"month": r[0], "income": float(r[1] or 0), "expense": float(r[2] or 0)}
                for r in c.fetchall()
            ]
        finally:
            conn.close()
