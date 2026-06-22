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

DEFAULT_SUBCATEGORIES = {
    "Alimentation": ["Courses", "Restaurant", "Fast-food"],
    "Logement": ["Loyer", "Électricité", "Eau", "Internet", "Assurance"],
    "Transports": ["Carburant", "Transport en commun", "Entretien"],
    "Santé": ["Médicaments", "Consultations", "Mutuelle"],
    "Loisirs": ["Sorties", "Sport", "Culture"],
    "Abonnements": ["Streaming", "Téléphone", "Autres abonnements"],
    "Achats": ["Vêtements", "Électronique", "Décoration"],
    "Investissements": ["Actions", "Cryptomonnaies", "Immobilier"],
    "Salaire": ["Salaire fixe", "Primes", "Heures supplémentaires"],
    "Aides": ["Allocations", "Aides au logement", "Autres aides"],
}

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
        
        # Ajouter les sous-catégories par défaut
        for category_name, subcategories in DEFAULT_SUBCATEGORIES.items():
            c.execute("SELECT id FROM categories WHERE name = ?", (category_name,))
            category_id = c.fetchone()
            if category_id:
                for subcategory in subcategories:
                    c.execute("""
                        INSERT OR IGNORE INTO subcategories (name, parent_category_id)
                        VALUES (?, ?)
                    """, (subcategory, category_id[0]))
    
    conn.commit()
    conn.close()

def add_category(name, type_):
    """Ajoute une nouvelle catégorie."""
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute("INSERT INTO categories (name, type) VALUES (?, ?)", (name, type_))
        conn.commit()
    except Exception:
        # Sur IntegrityError (nom dupliqué), la transaction implicite reste
        # ouverte et garde un verrou : rollback explicite avant de fermer,
        # sinon la base reste verrouillée ("database is locked").
        conn.rollback()
        raise
    finally:
        conn.close()

def delete_category(category_id):
    """Supprime une catégorie par son ID."""
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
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
    try:
        c = conn.cursor()
        c.execute(
            "UPDATE categories SET name = ?, type = ? WHERE id = ?",
            (new_name, new_type, category_id)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# Nouvelles fonctions pour les sous-catégories

def add_subcategory(name, parent_category_id):
    """Ajoute une nouvelle sous-catégorie."""
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO subcategories (name, parent_category_id) VALUES (?, ?)",
            (name, parent_category_id)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def delete_subcategory(subcategory_id):
    """Supprime une sous-catégorie par son ID."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM subcategories WHERE id = ?", (subcategory_id,))
    conn.commit()
    conn.close()

def get_subcategories(parent_category_id=None):
    """Récupère la liste des sous-catégories, filtrées par catégorie parente si précisé."""
    conn = get_connection()
    c = conn.cursor()
    if parent_category_id:
        c.execute("""
            SELECT s.*, c.name as parent_name, c.type as parent_type
            FROM subcategories s
            JOIN categories c ON c.id = s.parent_category_id
            WHERE parent_category_id = ?
        """, (parent_category_id,))
    else:
        c.execute("""
            SELECT s.*, c.name as parent_name, c.type as parent_type
            FROM subcategories s
            JOIN categories c ON c.id = s.parent_category_id
        """)
    subcategories = c.fetchall()
    conn.close()
    return subcategories

def update_subcategory(subcategory_id, new_name, new_parent_category_id=None):
    """Modifie une sous-catégorie existante."""
    conn = get_connection()
    c = conn.cursor()
    if new_parent_category_id:
        c.execute(
            "UPDATE subcategories SET name = ?, parent_category_id = ? WHERE id = ?",
            (new_name, new_parent_category_id, subcategory_id)
        )
    else:
        c.execute(
            "UPDATE subcategories SET name = ? WHERE id = ?",
            (new_name, subcategory_id)
        )
    conn.commit()
    conn.close()

