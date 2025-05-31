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
    # Create incomes table with category and updated_at
    c.execute("""
        CREATE TABLE IF NOT EXISTS incomes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT, -- Nouvelle colonne pour la catégorie
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Create expenses table with category and updated_at
    c.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT, -- Nouvelle colonne pour la catégorie
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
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
    # Migration : ajout de la colonne category si manquante
    for table in ('incomes', 'expenses'):
        try:
            c.execute(f"ALTER TABLE {table} ADD COLUMN category TEXT")
        except sqlite3.OperationalError:
            # La colonne existe déjà
            pass
        try:
            c.execute(f"ALTER TABLE {table} ADD COLUMN updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP")
        except sqlite3.OperationalError:
            # La colonne existe déjà
            pass
    conn.commit()
    conn.close()