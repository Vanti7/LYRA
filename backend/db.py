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
    
    # Créer une table temporaire pour les transactions
    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL DEFAULT CURRENT_DATE,
            type TEXT NOT NULL,  -- 'income' ou 'expense'
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Migrer les données des anciennes tables si elles existent
    try:
        # Migrer les revenus
        c.execute("""
            INSERT INTO transactions_new (date, type, label, amount, category, subcategory, created_at, updated_at)
            SELECT COALESCE(updated_at, CURRENT_DATE) as date, 'income' as type, 
                   label, amount, category, subcategory, 
                   COALESCE(updated_at, CURRENT_TIMESTAMP) as created_at,
                   COALESCE(updated_at, CURRENT_TIMESTAMP) as updated_at
            FROM incomes
        """)
        
        # Migrer les dépenses
        c.execute("""
            INSERT INTO transactions_new (date, type, label, amount, category, subcategory, created_at, updated_at)
            SELECT COALESCE(updated_at, CURRENT_DATE) as date, 'expense' as type,
                   label, amount, category, subcategory,
                   COALESCE(updated_at, CURRENT_TIMESTAMP) as created_at,
                   COALESCE(updated_at, CURRENT_TIMESTAMP) as updated_at
            FROM expenses
        """)
    except sqlite3.OperationalError:
        # Les tables n'existent pas encore, c'est normal pour une nouvelle installation
        pass

    # Supprimer les anciennes tables
    c.execute("DROP TABLE IF EXISTS incomes")
    c.execute("DROP TABLE IF EXISTS expenses")
    
    # Renommer la nouvelle table
    c.execute("DROP TABLE IF EXISTS transactions")
    c.execute("ALTER TABLE transactions_new RENAME TO transactions")
    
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
    
    conn.commit()
    conn.close()