import sqlite3

DB_FILE = 'budget.db'

def get_connection():
    """Return a new SQLite connection."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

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

    # Create budgets table (plafond mensuel par catégorie)
    c.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL UNIQUE,
            amount REAL NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()