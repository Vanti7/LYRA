"""Service métier budget — logique pure, sans dépendance à Qt.

Extrait de `backend.BudgetManager` (Phase 0 de la migration web, cf
`docs/MIGRATION_WEB.md`). Cette classe ne connaît ni PyQt ni QML : elle
encapsule uniquement les accès SQLite et les calculs. Elle est appelée
aujourd'hui par le wrapper Qt `BudgetManager`, et demain par les routers
FastAPI, sans modification.

Multi-utilisateur : toutes les opérations sont cloisonnées par `user_id`
(transmis au constructeur). Aucune requête ne voit les données d'un autre
utilisateur.

Contrairement au wrapper Qt historique, les méthodes ici laissent remonter
les exceptions (pas de `print` qui avale l'erreur) : c'est au consommateur
— wrapper Qt ou endpoint FastAPI — de décider quoi en faire.
"""

from datetime import datetime

from backend.db import get_connection
from backend.services.account_service import normalize_account


class BudgetService:
    """Opérations de budget (transactions, totaux, épargne) sur la base."""

    def __init__(self, user_id, connection_factory=get_connection):
        # connection_factory permet d'injecter une autre base (tests, FastAPI
        # multi-base plus tard) sans toucher à la logique.
        self._uid = user_id
        self._connect = connection_factory

    # ------------------------------------------------------------------ #
    # Transactions
    # ------------------------------------------------------------------ #
    def load_transactions(self):
        """Retourne toutes les transactions de l'utilisateur (récentes d'abord).

        Les colonnes account/bank (ajoutées par l'import) peuvent être absentes
        d'une base fraîche : on s'adapte au schéma présent.
        """
        conn = self._connect()
        try:
            c = conn.cursor()
            cols = {r[1] for r in c.execute("PRAGMA table_info(transactions)").fetchall()}
            acc = "account" if "account" in cols else "NULL AS account"
            bank = "bank" if "bank" in cols else "NULL AS bank"
            c.execute(
                f"""
                SELECT id, date, type, label, amount, category, subcategory,
                       {acc}, {bank}, created_at, updated_at
                FROM transactions
                WHERE user_id = ?
                ORDER BY date DESC
                """,
                (self._uid,),
            )
            txs = [dict(row) for row in c.fetchall()]
            # Normalise le compte (zéros initiaux) pour rester cohérent avec la
            # vue Comptes (sinon le filtre par compte ne correspondrait pas).
            for t in txs:
                if "account" in t:
                    t["account"] = normalize_account(t["account"])
            return txs
        finally:
            conn.close()

    def add_income(self, label, amount, category, date=None):
        """Ajoute un revenu. `date` au format 'YYYY-MM-DD', défaut = aujourd'hui."""
        self._add_transaction("income", label, amount, category, date)

    def add_expense(self, label, amount, category, date=None):
        """Ajoute une dépense. `date` au format 'YYYY-MM-DD', défaut = aujourd'hui."""
        self._add_transaction("expense", label, amount, category, date)

    def _add_transaction(self, tx_type, label, amount, category, date=None):
        date_str = date if date else datetime.now().strftime("%Y-%m-%d")
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                """
                INSERT INTO transactions (date, type, label, amount, category, user_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (date_str, tx_type, label, amount, category, self._uid),
            )
            conn.commit()
        finally:
            conn.close()

    def set_transaction_category(self, tx_id, category, apply_to_all_same_label=False):
        """Change la catégorie d'une transaction (sous-catégorie remise à NULL).

        Si `apply_to_all_same_label`, applique à toutes les transactions du même
        libellé ET même type (utile pour la longue traîne : virements récurrents,
        marchands répétés). Retourne le nombre de lignes mises à jour. Cloisonné :
        on ne touche jamais une transaction d'un autre utilisateur.
        """
        conn = self._connect()
        try:
            c = conn.cursor()
            if apply_to_all_same_label:
                c.execute(
                    "SELECT label, type FROM transactions WHERE id = ? AND user_id = ?",
                    (tx_id, self._uid),
                )
                row = c.fetchone()
                if row is None:
                    return 0
                c.execute(
                    """
                    UPDATE transactions
                    SET category = ?, subcategory = NULL, updated_at = CURRENT_TIMESTAMP
                    WHERE label = ? AND type = ? AND user_id = ?
                    """,
                    (category, row["label"], row["type"], self._uid),
                )
            else:
                c.execute(
                    """
                    UPDATE transactions
                    SET category = ?, subcategory = NULL, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ? AND user_id = ?
                    """,
                    (category, tx_id, self._uid),
                )
            conn.commit()
            return c.rowcount
        finally:
            conn.close()

    def recategorize_uncategorized(self, default_category="Non catégorisé"):
        """Ré-applique le moteur de règles aux transactions non catégorisées.

        Ne touche que les lignes encore en `default_category` ; chaque libellé
        reconnu par `rules.yaml` reçoit sa catégorie. Retourne le nombre mis à
        jour. Import paresseux du moteur pour éviter une dépendance au chargement
        du service.
        """
        from backend.categorization.rules_engine import RulesEngine

        engine = RulesEngine()
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "SELECT id, label FROM transactions WHERE category = ? AND user_id = ?",
                (default_category, self._uid),
            )
            pending = c.fetchall()
            updated = 0
            for row in pending:
                category, subcategory, _type = engine.categorize(row["label"])
                if category and category != default_category:
                    c.execute(
                        """
                        UPDATE transactions
                        SET category = ?, subcategory = ?, updated_at = CURRENT_TIMESTAMP
                        WHERE id = ? AND user_id = ?
                        """,
                        (category, subcategory, row["id"], self._uid),
                    )
                    updated += 1
            conn.commit()
            return updated
        finally:
            conn.close()

    def reset_data(self):
        """Vide les transactions de l'utilisateur."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute("DELETE FROM transactions WHERE user_id = ?", (self._uid,))
            conn.commit()
        finally:
            conn.close()

    # ------------------------------------------------------------------ #
    # Totaux
    # ------------------------------------------------------------------ #
    def get_total_income(self):
        return self._sum_amount(
            "SELECT SUM(amount) FROM transactions WHERE user_id = ? AND type = 'income'"
        )

    def get_total_expenses(self):
        return self._sum_amount(
            "SELECT SUM(amount) FROM transactions WHERE user_id = ? AND type = 'expense'"
        )

    def get_total_savings(self):
        """Total d'épargne (dépôts - retraits) sur la catégorie 'Epargne'."""
        return self._sum_amount(
            """
            SELECT SUM(CASE
                WHEN type = 'income' THEN amount
                WHEN type = 'expense' THEN -amount
                END)
            FROM transactions
            WHERE user_id = ? AND category = 'Epargne'
            """
        )

    def get_balance(self):
        """Solde disponible (revenus - dépenses)."""
        return self.get_total_income() - self.get_total_expenses()

    def _sum_amount(self, query):
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(query, (self._uid,))
            total = c.fetchone()[0] or 0.0
            return float(total)
        finally:
            conn.close()

    # ------------------------------------------------------------------ #
    # Épargne
    # ------------------------------------------------------------------ #
    def get_savings(self):
        """Retourne la dernière ligne d'épargne de l'utilisateur, défaut si vide."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "SELECT * FROM savings WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1",
                (self._uid,),
            )
            row = c.fetchone()
            if row:
                return dict(row)
            c.execute(
                """
                INSERT INTO savings (amount, target_amount, description, user_id)
                VALUES (0, 0, 'Épargne initiale', ?)
                """,
                (self._uid,),
            )
            conn.commit()
            return {"amount": 0, "target_amount": 0, "description": "Épargne initiale"}
        finally:
            conn.close()

    def update_savings(self, amount):
        """Met à jour le montant d'épargne (conserve cible et description)."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                """
                INSERT INTO savings (amount, target_amount, description, user_id)
                VALUES (?,
                    (SELECT target_amount FROM savings WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1),
                    (SELECT description FROM savings WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1),
                    ?
                )
                """,
                (amount, self._uid, self._uid, self._uid),
            )
            conn.commit()
        finally:
            conn.close()

    def set_savings_target(self, target):
        """Définit l'objectif d'épargne (conserve montant et description)."""
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                """
                INSERT INTO savings (amount, target_amount, description, user_id)
                VALUES (
                    (SELECT amount FROM savings WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1),
                    ?,
                    (SELECT description FROM savings WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1),
                    ?
                )
                """,
                (self._uid, target, self._uid, self._uid),
            )
            conn.commit()
        finally:
            conn.close()
