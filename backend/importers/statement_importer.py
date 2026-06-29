"""Importeur de relevés bancaires — générique et multi-formats.

Pipeline commun à toutes les banques : garantie du schéma, idempotence par
hash, insertion dans la table `transactions`. Le parsing spécifique à chaque
banque vit dans un module de format dédié (ex. `boursorama`) exposant
``parse(path, categorizer) -> (rows_read, [transactions])``.

Pensé pour l'agrégation multi-comptes : chaque relevé importé alimente le ou
les comptes correspondants (colonnes `account`/`bank`). Ajouter une banque =
ajouter un parseur + l'enregistrer dans `_get_parser`.
"""

import sqlite3

# Chemin par défaut de la base, aligné sur le reste du backend.
DB_FILE = "budget.db"

# Catégorie par défaut pour les lignes qu'aucune règle ne reconnaît.
CATEGORIE_NON_CLASSEE = "Non catégorisé"


# ---------------------------------------------------------------------------
# Schéma : table transactions + colonnes d'import (migrations idempotentes)
# ---------------------------------------------------------------------------

def ensure_transactions_schema(conn):
    """Garantit que `transactions` existe avec les colonnes nécessaires à
    l'import bancaire.

    Reproduit le `CREATE TABLE` de `backend/db.py::init_db()` (pour fonctionner
    sans PyQt6), puis ajoute les colonnes manquantes via `ALTER TABLE`
    (idempotent), et crée l'index UNIQUE d'idempotence sur `import_hash`.
    """
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # `expense_type` (fixe/variable/optimisable) est distinct de `type`.
    colonnes_import = {
        "merchant": "TEXT",
        "subcategory": "TEXT",
        "updated_at": "TIMESTAMP",
        "expense_type": "TEXT",
        "balance": "REAL",
        "value_date": "TEXT",
        "account": "TEXT",
        "bank": "TEXT",
        "import_hash": "TEXT",
        "user_id": "INTEGER",
    }
    for nom, type_sql in colonnes_import.items():
        try:
            c.execute(f"ALTER TABLE transactions ADD COLUMN {nom} {type_sql}")
        except sqlite3.OperationalError:
            pass  # La colonne existe déjà.

    # Idempotence d'import *par utilisateur* : un même relevé peut être importé
    # par deux utilisateurs différents sans que l'un soit vu comme doublon de
    # l'autre. On remplace l'ancien index global (import_hash) par un index
    # composite (import_hash, user_id).
    c.execute("DROP INDEX IF EXISTS idx_transactions_import_hash")
    c.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_transactions_import_hash_user "
        "ON transactions(import_hash, user_id)"
    )
    conn.commit()


# ---------------------------------------------------------------------------
# Résolution du parseur de format
# ---------------------------------------------------------------------------

# Banques supportées : (source, libellé, mapping à valider sur un vrai export ?).
# `needs_validation=True` = format implémenté d'après la doc/typique mais pas
# encore confirmé sur un fichier réel de cette banque.
SUPPORTED_SOURCES = [
    {"source": "boursorama", "bank": "Boursorama / BoursoBank", "needs_validation": False},
    {"source": "revolut", "bank": "Revolut", "needs_validation": False},
    {"source": "n26", "bank": "N26", "needs_validation": False},
    {"source": "sg", "bank": "Société Générale", "needs_validation": True},
    {"source": "bling", "bank": "Bling", "needs_validation": True},
]


def list_sources():
    """Liste des banques/formats supportés (pour l'UI d'import)."""
    return list(SUPPORTED_SOURCES)


def _get_parser(source):
    """Retourne la fonction de parsing pour une source bancaire donnée.

    Import paresseux pour éviter tout cycle (les parseurs importent ce module
    pour `CATEGORIE_NON_CLASSEE`).
    """
    from backend.importers import bling, boursorama, n26, revolut, sg

    parsers = {
        "boursorama": boursorama.parse,
        "revolut": revolut.parse,
        "n26": n26.parse,
        "sg": sg.parse,
        "bling": bling.parse,
    }
    if source in parsers:
        return parsers[source]
    raise ValueError(
        f"Format d'import inconnu : {source!r}. Connus : {sorted(parsers)}"
    )


# ---------------------------------------------------------------------------
# Import idempotent dans la table transactions
# ---------------------------------------------------------------------------

def import_statement(path, source="boursorama", db_path=DB_FILE, categorizer=None,
                     account=None, bank=None, user_id=None):
    """Importe un relevé bancaire dans la table `transactions`.

    Args:
        path: chemin du fichier (.xlsx / .csv).
        source: identifiant de format/banque (ex. "boursorama").
        db_path: chemin de la base SQLite.
        user_id: propriétaire des lignes importées (cloisonnement multi-user).
            L'idempotence est calculée par utilisateur.
        categorizer: objet optionnel `categorize(libelle, marchand) ->
            (categorie, sous_categorie, type)` (moteur de règles). Si None,
            tout est "Non catégorisé".
        account, bank: si fournis, **forcent** le compte/la banque des lignes
            importées (au lieu de ce que contient le fichier) — pour importer un
            relevé « dans » un compte existant. N'affecte pas l'idempotence (le
            hash ne dépend pas du compte).

    Returns:
        dict de synthèse : file, source, rows_read, imported,
        skipped_duplicates, skipped_invalid, uncategorized.
    """
    parse = _get_parser(source)
    rows_read, transactions = parse(path, categorizer)

    if account or bank:
        for tx in transactions:
            if account:
                tx["account"] = account
            if bank:
                tx["bank"] = bank

    conn = sqlite3.connect(db_path)
    try:
        ensure_transactions_schema(conn)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT import_hash FROM transactions WHERE import_hash IS NOT NULL AND user_id IS ?",
            (user_id,),
        )
        hashes_connus = {r[0] for r in cursor.fetchall()}

        resume = {
            "file": str(path),
            "source": source,
            "rows_read": rows_read,
            "imported": 0,
            "skipped_duplicates": 0,
            "skipped_invalid": rows_read - len(transactions),
            "uncategorized": 0,
        }

        hashes_dans_fichier = set()
        # Deux vraies opérations identiques le même jour partagent la même clé de
        # base (date|libellé|montant, le solde étant exclu — cf. importeurs). On
        # suffixe un index d'occurrence (#0, #1, ...) dans l'ordre du fichier :
        # on garde les répétitions réelles tout en restant idempotent au
        # réimport, y compris quand le solde a été recalculé entre deux exports.
        occurrences = {}
        for tx in transactions:
            base = tx["import_hash"]
            index = occurrences.get(base, 0)
            occurrences[base] = index + 1
            h = f"{base}#{index}"
            tx["import_hash"] = h

            if h in hashes_connus or h in hashes_dans_fichier:
                resume["skipped_duplicates"] += 1
                continue
            hashes_dans_fichier.add(h)

            cursor.execute(
                """
                INSERT OR IGNORE INTO transactions
                    (date, value_date, type, label, merchant, amount, category,
                     subcategory, expense_type, balance, account, bank, import_hash,
                     user_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tx["date"], tx["value_date"], tx["type"], tx["label"],
                    tx["merchant"], tx["amount"], tx["category"], tx["subcategory"],
                    tx["expense_type"], tx["balance"], tx["account"], tx["bank"],
                    tx["import_hash"], user_id,
                ),
            )
            if cursor.rowcount > 0:
                resume["imported"] += 1
                if tx["category"] == CATEGORIE_NON_CLASSEE:
                    resume["uncategorized"] += 1
            else:
                resume["skipped_duplicates"] += 1

        conn.commit()
        return resume
    finally:
        conn.close()
