import sqlite3
from .db import get_connection

DEFAULT_CATEGORIES = [
    # Dépenses
    ("Alimentation", "depense"),
    ("Logement", "depense"),
    ("Transports", "depense"),
    ("Santé", "depense"),
    ("Loisirs", "depense"),
    ("Abonnements", "depense"),
    ("Achats", "depense"),
    ("Investissements", "depense"),
    ("Autres", "depense"),
    # Revenus
    ("Salaire", "revenu"),
    ("Aides", "revenu"),
    ("Investissements", "revenu"),
    ("Autres", "revenu"),
]

def create_categories_table():
    """Crée la table des catégories si elle n'existe pas et ajoute les catégories par défaut si vide."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL -- 'revenu' ou 'depense'
        )
    """)
    # Ajout des catégories par défaut si la table est vide
    c.execute("SELECT COUNT(*) FROM categories")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT OR IGNORE INTO categories (name, type) VALUES (?, ?)", DEFAULT_CATEGORIES)
    conn.commit()
    conn.close()

def add_category(name, type_):
    """Ajoute une nouvelle catégorie."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO categories (name, type) VALUES (?, ?)", (name, type_))
    conn.commit()
    conn.close()

def delete_category(category_id):
    """Supprime une catégorie par son ID."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM categories WHERE id = ?", (category_id,))
    conn.commit()
    conn.close()

def get_categories(type_=None):
    """Récupère la liste des catégories, filtrées par type si précisé."""
    conn = get_connection()
    c = conn.cursor()
    if type_:
        c.execute("SELECT * FROM categories WHERE type = ?", (type_,))
    else:
        c.execute("SELECT * FROM categories")
    categories = c.fetchall()
    conn.close()
    return categories

def update_category(category_id, new_name, new_type):
    """Modifie le nom et/ou le type d'une catégorie existante."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE categories SET name = ?, type = ? WHERE id = ?",
        (new_name, new_type, category_id)
    )
    conn.commit()
    conn.close()

