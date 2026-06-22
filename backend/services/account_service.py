"""Service d'agrégation des comptes — vue « patrimoine » multi-comptes.

Python pur (connexion injectable). Dérive les comptes depuis les colonnes
`account`/`bank` des transactions (pas de table dédiée pour l'instant) :
chaque compte expose son **dernier solde connu** (colonne `balance`, fournie
par l'import Boursorama) ou, à défaut, le net des mouvements. Le total des
soldes constitue le patrimoine agrégé.

Cette fondation est indépendante de la source : import de relevés, saisie
manuelle, ou un futur agrégateur open banking l'alimenteront de la même façon.
"""

from backend.db import get_connection

DEFAULT_ACCOUNT_NAME = "Compte principal"


class AccountService:
    def __init__(self, connection_factory=get_connection):
        self._connect = connection_factory

    def list_accounts(self):
        """Liste des comptes agrégés (solde, nb de transactions, dernière date)."""
        conn = self._connect()
        try:
            c = conn.cursor()
            # Les colonnes account/bank/balance sont ajoutées par l'import
            # Boursorama (ALTER TABLE) et peuvent être absentes d'une base
            # fraîche (créée par init_db seul). On s'adapte au schéma présent.
            cols = {row[1] for row in c.execute("PRAGMA table_info(transactions)").fetchall()}
            acc_expr = "account" if "account" in cols else "NULL AS account"
            bank_expr = "bank" if "bank" in cols else "NULL AS bank"
            bal_expr = "balance" if "balance" in cols else "NULL AS balance"
            c.execute(
                f"""
                SELECT {acc_expr}, {bank_expr}, type, amount, {bal_expr}, date
                FROM transactions
                ORDER BY date, id
                """
            )
            rows = c.fetchall()
        finally:
            conn.close()

        groups: dict = {}
        for r in rows:
            key = r["account"] or ""
            g = groups.setdefault(
                key,
                {"account": key, "bank": None, "count": 0, "net": 0.0, "latest_balance": None, "last_date": None},
            )
            g["count"] += 1
            g["net"] += r["amount"] if r["type"] == "income" else -r["amount"]
            if r["bank"]:
                g["bank"] = r["bank"]
            # Lignes triées par (date, id) croissants : la dernière valeur non nulle
            # rencontrée est donc le solde le plus récent.
            if r["balance"] is not None:
                g["latest_balance"] = r["balance"]
            if r["date"] and (g["last_date"] is None or r["date"] > g["last_date"]):
                g["last_date"] = r["date"]

        accounts = []
        for key, g in groups.items():
            balance = g["latest_balance"] if g["latest_balance"] is not None else g["net"]
            accounts.append(
                {
                    "account": key,
                    "name": key or DEFAULT_ACCOUNT_NAME,
                    "bank": g["bank"] or "—",
                    "balance": round(float(balance), 2),
                    "transaction_count": g["count"],
                    "last_date": g["last_date"],
                }
            )
        accounts.sort(key=lambda a: a["balance"], reverse=True)
        return accounts

    def overview(self):
        """Comptes + patrimoine total agrégé."""
        accounts = self.list_accounts()
        total = round(sum(a["balance"] for a in accounts), 2)
        return {"total_balance": total, "accounts": accounts}
