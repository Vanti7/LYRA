"""Service des budgets (enveloppes mensuelles par catégorie).

Python pur, connexion injectable. Deux niveaux :

- `budgets` : le **modèle** d'une catégorie — un montant par défaut, un drapeau
  `rollover` (le solde de l'enveloppe se reporte d'un mois sur l'autre) et un
  ancrage `recurring` ('YYYY-MM' ou NULL : à partir de ce mois, le modèle
  s'assigne automatiquement chaque mois sans ressaisie).
- `budget_assignments` : le montant **réellement assigné** à une catégorie un
  mois donné ('YYYY-MM'), qui prime sur le modèle récurrent. Le report cumule
  l'assignation *effective* (explicite, sinon récurrente depuis l'ancrage).

`report(month)` calcule, pour chaque catégorie : reporté (carryover entrant),
assigné, dépensé (depuis `transactions`) et disponible. Le dépensé et le report
sont calculés ici (et non côté front) car le carryover nécessite tout
l'historique des assignations et des dépenses.

Multi-utilisateur : tout est cloisonné par `user_id` (constructeur). Les
contraintes d'unicité sont composites (category+user_id, etc.), donc les
upserts `ON CONFLICT` ne peuvent pas toucher la ligne d'un autre utilisateur.
"""

from backend.db import get_connection


def _next_month(ym):
    """'2026-06' -> '2026-07'."""
    y, m = (int(x) for x in ym.split("-"))
    if m == 12:
        return f"{y + 1}-01"
    return f"{y}-{m + 1:02d}"


def _prev_month(ym):
    """'2026-06' -> '2026-05'."""
    y, m = (int(x) for x in ym.split("-"))
    if m == 1:
        return f"{y - 1}-12"
    return f"{y}-{m - 1:02d}"


# Clé de réglage : jour-seuil de rattachement des revenus au mois suivant.
INCOME_SHIFT_DAY = "income_shift_day"
DEFAULT_INCOME_SHIFT_DAY = 25


class BudgetPlanService:
    def __init__(self, user_id, connection_factory=get_connection):
        self._uid = user_id
        self._connect = connection_factory

    # --- Modèle (budgets) ---------------------------------------------------

    def list_budgets(self):
        """Liste des modèles (catégorie -> montant + rollover + récurrence)."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "SELECT category, amount, rollover, recurring FROM budgets WHERE user_id = ? ORDER BY category",
                (self._uid,),
            )
            return [self._budget_row(r) for r in c.fetchall()]
        finally:
            conn.close()

    @staticmethod
    def _budget_row(r):
        return {
            "category": r["category"],
            "amount": float(r["amount"]),
            "rollover": bool(r["rollover"]),
            "recurring": r["recurring"] is not None,
        }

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
                INSERT INTO budgets (category, amount, rollover, user_id) VALUES (?, ?, ?, ?)
                ON CONFLICT(category, user_id) DO UPDATE SET amount = excluded.amount,
                                                             updated_at = CURRENT_TIMESTAMP
                """,
                (category, amount, roll, self._uid),
            )
            if rollover is not None:
                c.execute(
                    "UPDATE budgets SET rollover = ?, updated_at = CURRENT_TIMESTAMP WHERE category = ? AND user_id = ?",
                    (int(bool(rollover)), category, self._uid),
                )
            conn.commit()
            return self._fetch(c, category)
        finally:
            conn.close()

    def set_rollover(self, category, enabled):
        """Active/désactive le report pour une catégorie (crée le modèle si besoin)."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                """
                INSERT INTO budgets (category, amount, rollover, user_id) VALUES (?, 0, ?, ?)
                ON CONFLICT(category, user_id) DO UPDATE SET rollover = excluded.rollover,
                                                             updated_at = CURRENT_TIMESTAMP
                """,
                (category, int(bool(enabled)), self._uid),
            )
            conn.commit()
            return self._fetch(c, category)
        finally:
            conn.close()

    def set_recurring(self, category, month):
        """Active la récurrence (ancrage = `month`) ou la désactive (`month=None`).

        Récurrente => le montant modèle s'assigne automatiquement à partir de
        l'ancrage. Crée le modèle si besoin.
        """
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                """
                INSERT INTO budgets (category, amount, recurring, user_id) VALUES (?, 0, ?, ?)
                ON CONFLICT(category, user_id) DO UPDATE SET recurring = excluded.recurring,
                                                             updated_at = CURRENT_TIMESTAMP
                """,
                (category, month, self._uid),
            )
            conn.commit()
            return self._fetch(c, category)
        finally:
            conn.close()

    def _fetch(self, c, category):
        c.execute(
            "SELECT category, amount, rollover, recurring FROM budgets WHERE category = ? AND user_id = ?",
            (category, self._uid),
        )
        return self._budget_row(c.fetchone())

    def delete_budget(self, category):
        """Supprime le modèle d'une catégorie et toutes ses assignations."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute("DELETE FROM budgets WHERE category = ? AND user_id = ?", (category, self._uid))
            c.execute(
                "DELETE FROM budget_assignments WHERE category = ? AND user_id = ?",
                (category, self._uid),
            )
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
                "SELECT category, amount FROM budget_assignments WHERE month = ? AND user_id = ? ORDER BY category",
                (month, self._uid),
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
                "INSERT OR IGNORE INTO budgets (category, amount, rollover, user_id) VALUES (?, ?, 1, ?)",
                (category, amount, self._uid),
            )
            c.execute(
                """
                INSERT INTO budget_assignments (category, month, amount, user_id) VALUES (?, ?, ?, ?)
                ON CONFLICT(category, month, user_id) DO UPDATE SET amount = excluded.amount,
                                                                    updated_at = CURRENT_TIMESTAMP
                """,
                (category, month, amount, self._uid),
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
                "DELETE FROM budget_assignments WHERE category = ? AND month = ? AND user_id = ?",
                (category, month, self._uid),
            )
            conn.commit()
        finally:
            conn.close()

    # --- Réglages -----------------------------------------------------------

    def get_income_shift_day(self):
        """Jour-seuil de rattachement des revenus au mois suivant.

        Un revenu daté au jour >= seuil compte dans le budget du mois suivant
        (paie de fin de mois). 0 = désactivé. Défaut = 25.
        """
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "SELECT value FROM settings WHERE key = ? AND user_id = ?",
                (INCOME_SHIFT_DAY, self._uid),
            )
            r = c.fetchone()
        finally:
            conn.close()
        if r is None or r["value"] is None:
            return DEFAULT_INCOME_SHIFT_DAY
        try:
            return max(0, min(28, int(r["value"])))
        except (TypeError, ValueError):
            return DEFAULT_INCOME_SHIFT_DAY

    def set_income_shift_day(self, day):
        """Définit le jour-seuil (borné 0..28 ; 0 = désactivé)."""
        day = max(0, min(28, int(day)))
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                """
                INSERT INTO settings (key, value, user_id) VALUES (?, ?, ?)
                ON CONFLICT(key, user_id) DO UPDATE SET value = excluded.value,
                                                        updated_at = CURRENT_TIMESTAMP
                """,
                (INCOME_SHIFT_DAY, str(day), self._uid),
            )
            conn.commit()
        finally:
            conn.close()
        return {"income_shift_day": day}

    # --- Report mensuel (le cœur) -------------------------------------------

    def report(self, month):
        """Vue budgétaire d'un mois avec report cumulé des enveloppes.

        Renvoie un dict : totaux du mois + une ligne par catégorie (reporté,
        assigné, dépensé, disponible, rollover, recurring).

        L'assignation *effective* d'un mois = montant explicite si présent,
        sinon le montant modèle quand la catégorie est récurrente et que le mois
        est >= à son ancrage (sinon 0). Le report cumule cette assignation
        effective ; l'ancrage borne le passé pour ne fabriquer aucun historique.
        """
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "SELECT category, amount, rollover, recurring FROM budgets WHERE user_id = ?",
                (self._uid,),
            )
            templates = {
                r["category"]: {
                    "amount": float(r["amount"]),
                    "rollover": bool(r["rollover"]),
                    "recurring": r["recurring"],  # mois d'ancrage 'YYYY-MM' ou None
                }
                for r in c.fetchall()
            }
            c.execute(
                "SELECT category, month, amount FROM budget_assignments WHERE user_id = ?",
                (self._uid,),
            )
            assigned = {(r["category"], r["month"]): float(r["amount"]) for r in c.fetchall()}
            c.execute(
                """
                SELECT category, substr(date, 1, 7) AS m, SUM(amount) AS s
                FROM transactions WHERE user_id = ? AND type = 'expense'
                GROUP BY category, m
                """,
                (self._uid,),
            )
            spent = {(r["category"], r["m"]): float(r["s"]) for r in c.fetchall()}

            shift = self.get_income_shift_day()
            if shift > 0:
                # Revenus du budget de `month` = ceux datés dans `month` avant le
                # seuil + ceux du mois précédent au seuil ou après (paie de fin
                # de mois rattachée au mois qu'elle finance).
                c.execute(
                    """
                    SELECT COALESCE(SUM(amount), 0) AS s FROM transactions
                    WHERE user_id = ? AND type = 'income' AND (
                        (substr(date, 1, 7) = ? AND CAST(substr(date, 9, 2) AS INTEGER) < ?)
                        OR
                        (substr(date, 1, 7) = ? AND CAST(substr(date, 9, 2) AS INTEGER) >= ?)
                    )
                    """,
                    (self._uid, month, shift, _prev_month(month), shift),
                )
            else:
                c.execute(
                    "SELECT COALESCE(SUM(amount), 0) AS s FROM transactions "
                    "WHERE user_id = ? AND type = 'income' AND substr(date, 1, 7) = ?",
                    (self._uid, month),
                )
            income = float(c.fetchone()["s"])
        finally:
            conn.close()

        def effective_assigned(cat, m):
            if (cat, m) in assigned:
                return assigned[(cat, m)]
            t = templates.get(cat)
            if t and t["recurring"] is not None and m >= t["recurring"]:
                return t["amount"]
            return 0.0

        categories = set(templates)
        categories |= {cat for (cat, _m) in assigned}
        categories |= {cat for (cat, _m) in spent}

        rows = []
        for cat in sorted(categories):
            tmpl = templates.get(cat)
            rollover = tmpl["rollover"] if tmpl else False
            # Mois de départ du cumul = 1er mois actif (assignation, dépense ou
            # ancrage de récurrence) ; au-delà l'assignation effective est 0.
            history = [m for (cc, m) in assigned if cc == cat]
            history += [m for (cc, m) in spent if cc == cat]
            if tmpl and tmpl["recurring"] is not None:
                history.append(tmpl["recurring"])

            carryover = 0.0
            if rollover and history:
                m = min(history)
                while m < month:
                    carryover += effective_assigned(cat, m) - spent.get((cat, m), 0.0)
                    m = _next_month(m)

            a = effective_assigned(cat, month)
            s = spent.get((cat, month), 0.0)
            rows.append(
                {
                    "category": cat,
                    "carryover": round(carryover, 2),
                    "assigned": round(a, 2),
                    "spent": round(s, 2),
                    "available": round(carryover + a - s, 2),
                    "rollover": rollover,
                    "recurring": bool(tmpl and tmpl["recurring"] is not None),
                    "template": tmpl["amount"] if tmpl else None,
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
            "income_shift_day": shift,
            "categories": rows,
        }
