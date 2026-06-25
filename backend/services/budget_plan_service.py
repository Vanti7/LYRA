"""Service des budgets (enveloppes mensuelles par catégorie).

Python pur, connexion injectable. Deux niveaux :

- `budgets` : le **modèle** d'une catégorie — un montant par défaut + un drapeau
  `rollover` (le solde de l'enveloppe se reporte d'un mois sur l'autre).
- `budget_assignments` : le montant **réellement assigné** à une catégorie un
  mois donné ('YYYY-MM'). Le report cumule ces assignations explicites.

`report(month)` calcule, pour chaque catégorie : reporté (carryover entrant),
assigné, dépensé (depuis `transactions`) et disponible. Le dépensé et le report
sont calculés ici (et non côté front) car le carryover nécessite tout
l'historique des assignations et des dépenses.
"""

from backend.db import get_connection


def _next_month(ym):
    """'2026-06' -> '2026-07'."""
    y, m = (int(x) for x in ym.split("-"))
    if m == 12:
        return f"{y + 1}-01"
    return f"{y}-{m + 1:02d}"


class BudgetPlanService:
    def __init__(self, connection_factory=get_connection):
        self._connect = connection_factory

    # --- Modèle (budgets) ---------------------------------------------------

    def list_budgets(self):
        """Liste des modèles (catégorie -> montant par défaut + rollover)."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute("SELECT category, amount, rollover FROM budgets ORDER BY category")
            return [
                {"category": r["category"], "amount": float(r["amount"]), "rollover": bool(r["rollover"])}
                for r in c.fetchall()
            ]
        finally:
            conn.close()

    def set_budget(self, category, amount, rollover=None):
        """Définit (ou met à jour) le modèle d'une catégorie.

        `rollover=None` conserve la valeur existante (défaut 1 à la création).
        """
        conn = self._connect()
        try:
            c = conn.cursor()
            roll = 1 if rollover is None else int(bool(rollover))
            c.execute(
                """
                INSERT INTO budgets (category, amount, rollover) VALUES (?, ?, ?)
                ON CONFLICT(category) DO UPDATE SET amount = excluded.amount,
                                                    updated_at = CURRENT_TIMESTAMP
                """,
                (category, amount, roll),
            )
            if rollover is not None:
                c.execute(
                    "UPDATE budgets SET rollover = ?, updated_at = CURRENT_TIMESTAMP WHERE category = ?",
                    (int(bool(rollover)), category),
                )
            conn.commit()
            c.execute("SELECT category, amount, rollover FROM budgets WHERE category = ?", (category,))
            r = c.fetchone()
            return {"category": r["category"], "amount": float(r["amount"]), "rollover": bool(r["rollover"])}
        finally:
            conn.close()

    def set_rollover(self, category, enabled):
        """Active/désactive le report pour une catégorie (crée le modèle si besoin)."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                """
                INSERT INTO budgets (category, amount, rollover) VALUES (?, 0, ?)
                ON CONFLICT(category) DO UPDATE SET rollover = excluded.rollover,
                                                    updated_at = CURRENT_TIMESTAMP
                """,
                (category, int(bool(enabled))),
            )
            conn.commit()
            c.execute("SELECT category, amount, rollover FROM budgets WHERE category = ?", (category,))
            r = c.fetchone()
            return {"category": r["category"], "amount": float(r["amount"]), "rollover": bool(r["rollover"])}
        finally:
            conn.close()

    def delete_budget(self, category):
        """Supprime le modèle d'une catégorie et toutes ses assignations."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute("DELETE FROM budgets WHERE category = ?", (category,))
            c.execute("DELETE FROM budget_assignments WHERE category = ?", (category,))
            conn.commit()
        finally:
            conn.close()

    # --- Assignations mensuelles (budget_assignments) -----------------------

    def list_assignments(self, month):
        """Assignations d'un mois ('YYYY-MM')."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "SELECT category, amount FROM budget_assignments WHERE month = ? ORDER BY category",
                (month,),
            )
            return [{"category": r["category"], "amount": float(r["amount"])} for r in c.fetchall()]
        finally:
            conn.close()

    def set_assignment(self, category, month, amount):
        """Assigne un montant à une catégorie pour un mois donné.

        Garantit l'existence d'un modèle (`budgets`) pour porter le drapeau
        `rollover` (report activé par défaut).
        """
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "INSERT OR IGNORE INTO budgets (category, amount, rollover) VALUES (?, ?, 1)",
                (category, amount),
            )
            c.execute(
                """
                INSERT INTO budget_assignments (category, month, amount) VALUES (?, ?, ?)
                ON CONFLICT(category, month) DO UPDATE SET amount = excluded.amount,
                                                           updated_at = CURRENT_TIMESTAMP
                """,
                (category, month, amount),
            )
            conn.commit()
        finally:
            conn.close()
        return {"category": category, "month": month, "amount": float(amount)}

    def delete_assignment(self, category, month):
        """Supprime l'assignation d'une catégorie pour un mois."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "DELETE FROM budget_assignments WHERE category = ? AND month = ?",
                (category, month),
            )
            conn.commit()
        finally:
            conn.close()

    # --- Report mensuel (le cœur) -------------------------------------------

    def report(self, month):
        """Vue budgétaire d'un mois avec report cumulé des enveloppes.

        Renvoie un dict : totaux du mois + une ligne par catégorie (reporté,
        assigné, dépensé, disponible, rollover).
        """
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute("SELECT category, amount, rollover FROM budgets")
            templates = {
                r["category"]: {"amount": float(r["amount"]), "rollover": bool(r["rollover"])}
                for r in c.fetchall()
            }
            c.execute("SELECT category, month, amount FROM budget_assignments")
            assigned = {(r["category"], r["month"]): float(r["amount"]) for r in c.fetchall()}
            c.execute(
                """
                SELECT category, substr(date, 1, 7) AS m, SUM(amount) AS s
                FROM transactions WHERE type = 'expense'
                GROUP BY category, m
                """
            )
            spent = {(r["category"], r["m"]): float(r["s"]) for r in c.fetchall()}
            c.execute(
                "SELECT COALESCE(SUM(amount), 0) AS s FROM transactions "
                "WHERE type = 'income' AND substr(date, 1, 7) = ?",
                (month,),
            )
            income = float(c.fetchone()["s"])
        finally:
            conn.close()

        categories = set(templates)
        categories |= {cat for (cat, _m) in assigned}
        categories |= {cat for (cat, _m) in spent}

        rows = []
        for cat in sorted(categories):
            rollover = templates[cat]["rollover"] if cat in templates else False
            # Mois d'activité de la catégorie (assignation ou dépense).
            history = [m for (cc, m) in assigned if cc == cat]
            history += [m for (cc, m) in spent if cc == cat]

            carryover = 0.0
            if rollover and history:
                m = min(history)
                while m < month:
                    carryover += assigned.get((cat, m), 0.0) - spent.get((cat, m), 0.0)
                    m = _next_month(m)

            a = assigned.get((cat, month), 0.0)
            s = spent.get((cat, month), 0.0)
            rows.append(
                {
                    "category": cat,
                    "carryover": round(carryover, 2),
                    "assigned": round(a, 2),
                    "spent": round(s, 2),
                    "available": round(carryover + a - s, 2),
                    "rollover": rollover,
                    "template": templates[cat]["amount"] if cat in templates else None,
                }
            )

        total_assigned = round(sum(r["assigned"] for r in rows), 2)
        total_spent = round(sum(r["spent"] for r in rows), 2)
        return {
            "month": month,
            "income": round(income, 2),
            "assigned": total_assigned,
            "spent": total_spent,
            "to_assign": round(income - total_assigned, 2),
            "rest_to_live": round(income - total_spent, 2),
            "categories": rows,
        }
