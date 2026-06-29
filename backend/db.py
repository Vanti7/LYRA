import sqlite3

DB_FILE = 'budget.db'

# Compte propriétaire : toutes les données pré-multi-user (créées avant
# l'introduction des comptes) lui sont rattachées lors de la migration.
# Le mot de passe reste NULL jusqu'à ce qu'il soit défini (login/register,
# commit 2) — la ligne existe pour pouvoir cloisonner l'historique dès
# maintenant.
OWNER_EMAIL = 'florent.olivanti@gmail.com'
OWNER_DISPLAY_NAME = 'Florent'

# Tables « de données » à cloisonner par utilisateur (reçoivent une colonne
# user_id pointant vers users.id).
USER_SCOPED_TABLES = (
    'transactions',
    'savings',
    'categories',
    'subcategories',
    'budgets',
    'budget_assignments',
)


def get_connection():
    """Return a new SQLite connection."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def _table_has_column(cursor, table, column):
    """True si `column` existe déjà sur `table` (introspection PRAGMA)."""
    cursor.execute(f"PRAGMA table_info({table})")
    return any(row[1] == column for row in cursor.fetchall())


def _rebuild_table(cursor, table, create_sql, columns, marker, owner_id):
    """Reconstruit une table pour passer ses contraintes d'unicité en
    *par-utilisateur* (SQLite ne sait pas modifier une contrainte en place).

    Idempotent : on inspecte le `sql` stocké dans sqlite_master et on ne
    reconstruit que si `marker` (la nouvelle clause UNIQUE) en est absent.
    `columns` est la liste des colonnes de la NOUVELLE table ; pour celles qui
    n'existent pas encore dans l'ancienne (ex. user_id sur `settings`), on
    injecte `owner_id` par défaut.
    """
    cursor.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name = ?", (table,)
    )
    row = cursor.fetchone()
    if row is None or marker in (row[0] or ""):
        return  # table absente, ou déjà migrée

    old_cols = {r[1] for r in cursor.execute(f"PRAGMA table_info({table})").fetchall()}
    tmp = f"{table}__mu_new"
    cursor.execute(f"DROP TABLE IF EXISTS {tmp}")
    cursor.execute(create_sql.format(name=tmp))
    select_exprs = ", ".join(
        col if col in old_cols else f"{owner_id} AS {col}" for col in columns
    )
    cursor.execute(
        f"INSERT INTO {tmp} ({', '.join(columns)}) SELECT {select_exprs} FROM {table}"
    )
    cursor.execute(f"DROP TABLE {table}")
    cursor.execute(f"ALTER TABLE {tmp} RENAME TO {table}")


def _migrate_to_multi_user(cursor):
    """Introduit le multi-utilisateur de façon idempotente.

    1. Crée les tables `users` et `sessions`.
    2. Garantit l'existence du compte propriétaire (OWNER_EMAIL).
    3. Ajoute `user_id` à chaque table de données si absente.
    4. Rattache toutes les lignes orphelines (user_id IS NULL) au propriétaire.
    5. Reconstruit les tables dont l'unicité doit devenir *par-utilisateur*
       (categories.name, budgets.category, budget_assignments(category, month),
       settings.key) — sinon un upsert d'un utilisateur écraserait la ligne
       d'un autre.

    Réexécutable sans effet de bord.
    """
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT,
            display_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Sessions côté serveur : on stocke le SHA-256 d'un token opaque (jamais le
    # token en clair). Le cookie httpOnly porte le token ; la session est ainsi
    # révocable (vrai logout) et expirable, sans lib de signature.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP NOT NULL
        )
    """)

    # Compte propriétaire (idempotent grâce au UNIQUE sur email).
    cursor.execute(
        "INSERT OR IGNORE INTO users (email, display_name) VALUES (?, ?)",
        (OWNER_EMAIL, OWNER_DISPLAY_NAME),
    )
    cursor.execute("SELECT id FROM users WHERE email = ?", (OWNER_EMAIL,))
    owner_id = cursor.fetchone()[0]

    # Colonne user_id + backfill sur chaque table de données.
    for table in USER_SCOPED_TABLES:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name = ?",
            (table,),
        )
        if cursor.fetchone() is None:
            continue  # table pas encore créée à ce stade
        if not _table_has_column(cursor, table, "user_id"):
            cursor.execute(
                f"ALTER TABLE {table} ADD COLUMN user_id INTEGER REFERENCES users(id)"
            )
        cursor.execute(
            f"UPDATE {table} SET user_id = ? WHERE user_id IS NULL", (owner_id,)
        )

    # Passage des contraintes d'unicité en par-utilisateur (reconstruction).
    _rebuild_table(
        cursor, "categories",
        """
        CREATE TABLE {name} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            user_id INTEGER REFERENCES users(id),
            UNIQUE(name, user_id)
        )
        """,
        ["id", "name", "type", "user_id"],
        "UNIQUE(name, user_id)", owner_id,
    )
    _rebuild_table(
        cursor, "budgets",
        """
        CREATE TABLE {name} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            rollover INTEGER NOT NULL DEFAULT 1,
            recurring TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER REFERENCES users(id),
            UNIQUE(category, user_id)
        )
        """,
        ["id", "category", "amount", "rollover", "recurring", "updated_at", "user_id"],
        "UNIQUE(category, user_id)", owner_id,
    )
    _rebuild_table(
        cursor, "budget_assignments",
        """
        CREATE TABLE {name} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            month TEXT NOT NULL,
            amount REAL NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER REFERENCES users(id),
            UNIQUE(category, month, user_id)
        )
        """,
        ["id", "category", "month", "amount", "updated_at", "user_id"],
        "UNIQUE(category, month, user_id)", owner_id,
    )
    _rebuild_table(
        cursor, "settings",
        """
        CREATE TABLE {name} (
            key TEXT NOT NULL,
            value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER REFERENCES users(id),
            UNIQUE(key, user_id)
        )
        """,
        ["key", "value", "updated_at", "user_id"],
        "UNIQUE(key, user_id)", owner_id,
    )

    # Idempotence d'import : l'index unique sur import_hash doit devenir
    # composite (import_hash, user_id) pour que deux utilisateurs puissent
    # importer le même relevé. On ne le fait que si la colonne import_hash
    # existe déjà (ajoutée par l'importeur ; absente d'une base fraîche).
    if _table_has_column(cursor, "transactions", "import_hash"):
        cursor.execute("DROP INDEX IF EXISTS idx_transactions_import_hash")
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_transactions_import_hash_user "
            "ON transactions(import_hash, user_id)"
        )


def init_db():
    """Initialize or migrate the database schema."""
    conn = get_connection()
    c = conn.cursor()

    # On garantit l'existence de la table unifiée transactions SANS jamais la
    # supprimer : si elle existe déjà (avec son historique et, le cas échéant,
    # les colonnes d'import enrichies ajoutées par l'importeur), ce CREATE est
    # un no-op. C'est le point clé pour ne plus jamais perdre l'historique.
    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL DEFAULT CURRENT_DATE,
            type TEXT NOT NULL,
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migration ponctuelle des anciennes tables incomes/expenses : on AJOUTE
    # leurs lignes à transactions (jamais de DROP/REPLACE de la vraie table),
    # puis on supprime ces tables legacy. Elles n'ont pas de colonne
    # subcategory -> on insère NULL. Cf BUGS.md.
    c.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('incomes', 'expenses')"
    )
    anciennes_tables = {row[0] for row in c.fetchall()}
    for legacy, tx_type in (("incomes", "income"), ("expenses", "expense")):
        if legacy in anciennes_tables:
            c.execute(
                f"""
                INSERT INTO transactions (date, type, label, amount, category, subcategory, created_at, updated_at)
                SELECT COALESCE(updated_at, CURRENT_DATE), ?, label, amount, category, NULL,
                       COALESCE(updated_at, CURRENT_TIMESTAMP),
                       COALESCE(updated_at, CURRENT_TIMESTAMP)
                FROM {legacy}
                """,
                (tx_type,),
            )
            c.execute(f"DROP TABLE {legacy}")

    # Nettoyage d'une éventuelle transactions_new laissée par une migration
    # interrompue d'une version antérieure (le bug ci-dessus pouvait planter
    # en plein milieu).
    c.execute("DROP TABLE IF EXISTS transactions_new")

    # Create savings table
    c.execute("""
        CREATE TABLE IF NOT EXISTS savings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            target_amount REAL,
            description TEXT,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create categories table
    c.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL -- 'revenu' ou 'depense'
        )
    """)
    
    # Create subcategories table
    c.execute("""
        CREATE TABLE IF NOT EXISTS subcategories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            parent_category_id INTEGER NOT NULL,
            FOREIGN KEY (parent_category_id) REFERENCES categories(id) ON DELETE CASCADE,
            UNIQUE(name, parent_category_id)
        )
    """)

    # Create budgets table (modèle mensuel par catégorie). `amount` = montant
    # par défaut ; `rollover` = le solde de l'enveloppe se reporte d'un mois sur
    # l'autre ; `recurring` = mois d'ancrage 'YYYY-MM' à partir duquel le modèle
    # s'assigne automatiquement chaque mois (NULL = non récurrente). L'ancrage
    # borne le report : aucun historique antérieur n'est fabriqué.
    c.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL UNIQUE,
            amount REAL NOT NULL,
            rollover INTEGER NOT NULL DEFAULT 1,
            recurring TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migration : ajoute les colonnes `rollover`/`recurring` aux bases
    # antérieures (le CREATE ci-dessus est un no-op si la table existe déjà).
    budget_cols = {row[1] for row in c.execute("PRAGMA table_info(budgets)").fetchall()}
    if "rollover" not in budget_cols:
        c.execute("ALTER TABLE budgets ADD COLUMN rollover INTEGER NOT NULL DEFAULT 1")
    if "recurring" not in budget_cols:
        c.execute("ALTER TABLE budgets ADD COLUMN recurring TEXT")

    # Assignations mensuelles : montant réellement budgété pour une catégorie un
    # mois donné ('YYYY-MM'). Le `budgets.amount` n'est qu'un modèle par défaut.
    # Le report (carryover) cumule ces assignations explicites mois après mois.
    c.execute("""
        CREATE TABLE IF NOT EXISTS budget_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            month TEXT NOT NULL, -- 'YYYY-MM'
            amount REAL NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(category, month)
        )
    """)

    # Réglages clé/valeur (global app). Ex. `income_shift_day` : jour-seuil à
    # partir duquel un revenu est rattaché au budget du mois suivant (paie de
    # fin de mois). Pas dans USER_SCOPED_TABLES pour l'instant — à scoper avec
    # le chantier multi-user si besoin.
    c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Multi-utilisateur : table users + colonne user_id sur les données, en
    # dernier pour que toutes les tables ci-dessus existent déjà.
    _migrate_to_multi_user(c)

    conn.commit()
    conn.close()