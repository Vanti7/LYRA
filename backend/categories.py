import sqlite3
from .db import OWNER_EMAIL, get_connection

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


def seed_default_categories(conn, user_id):
    """Sème les catégories/sous-catégories par défaut pour un utilisateur.

    Idempotent (INSERT OR IGNORE sur l'unicité par-utilisateur). Utilise la
    connexion fournie sans la fermer — l'appelant gère le commit/close.
    """
    c = conn.cursor()
    c.executemany(
        "INSERT OR IGNORE INTO categories (name, type, user_id) VALUES (?, ?, ?)",
        [(name, type_, user_id) for name, type_ in DEFAULT_CATEGORIES],
    )
    for category_name, subcategories in DEFAULT_SUBCATEGORIES.items():
        c.execute(
            "SELECT id FROM categories WHERE name = ? AND user_id = ?",
            (category_name, user_id),
        )
        row = c.fetchone()
        if row:
            for subcategory in subcategories:
                c.execute(
                    """
                    INSERT OR IGNORE INTO subcategories (name, parent_category_id, user_id)
                    VALUES (?, ?, ?)
                    """,
                    (subcategory, row[0], user_id),
                )


def create_categories_table():
    """Garantit les catégories par défaut du compte propriétaire.

    La table est créée par `db.init_db` ; ici on ne fait que semer les défauts
    pour le propriétaire d'une base fraîche (s'il n'a encore aucune catégorie).
    Les autres utilisateurs reçoivent leurs défauts à l'inscription. No-op sur
    une base déjà peuplée (cas réel : l'historique migré porte déjà ses
    catégories).
    """
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute("SELECT id FROM users WHERE email = ?", (OWNER_EMAIL,))
        owner = c.fetchone()
        if owner is None:
            return
        owner_id = owner[0]
        c.execute("SELECT COUNT(*) FROM categories WHERE user_id = ?", (owner_id,))
        if c.fetchone()[0] == 0:
            seed_default_categories(conn, owner_id)
            conn.commit()
    finally:
        conn.close()


def add_category(user_id, name, type_):
    """Ajoute une nouvelle catégorie pour un utilisateur."""
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute(
            "INSERT INTO categories (name, type, user_id) VALUES (?, ?, ?)",
            (name, type_, user_id),
        )
        conn.commit()
    except Exception:
        # Sur IntegrityError (nom dupliqué), la transaction implicite reste
        # ouverte et garde un verrou : rollback explicite avant de fermer,
        # sinon la base reste verrouillée ("database is locked").
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_category(user_id, category_id):
    """Supprime une catégorie de l'utilisateur par son ID."""
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute(
            "DELETE FROM categories WHERE id = ? AND user_id = ?", (category_id, user_id)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_categories(user_id, type_=None):
    """Récupère les catégories de l'utilisateur, filtrées par type si précisé."""
    conn = get_connection()
    c = conn.cursor()
    if type_:
        c.execute(
            "SELECT * FROM categories WHERE user_id = ? AND type = ?", (user_id, type_)
        )
    else:
        c.execute("SELECT * FROM categories WHERE user_id = ?", (user_id,))
    categories = c.fetchall()
    conn.close()
    return categories


def update_category(user_id, category_id, new_name, new_type):
    """Modifie le nom et/ou le type d'une catégorie de l'utilisateur."""
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute(
            "UPDATE categories SET name = ?, type = ? WHERE id = ? AND user_id = ?",
            (new_name, new_type, category_id, user_id),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# Nouvelles fonctions pour les sous-catégories

def add_subcategory(user_id, name, parent_category_id):
    """Ajoute une nouvelle sous-catégorie."""
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO subcategories (name, parent_category_id, user_id) VALUES (?, ?, ?)",
            (name, parent_category_id, user_id),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def delete_subcategory(user_id, subcategory_id):
    """Supprime une sous-catégorie de l'utilisateur par son ID."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "DELETE FROM subcategories WHERE id = ? AND user_id = ?",
        (subcategory_id, user_id),
    )
    conn.commit()
    conn.close()


def get_subcategories(user_id, parent_category_id=None):
    """Récupère les sous-catégories de l'utilisateur, filtrées par parente si précisé."""
    conn = get_connection()
    c = conn.cursor()
    if parent_category_id:
        c.execute(
            """
            SELECT s.*, c.name as parent_name, c.type as parent_type
            FROM subcategories s
            JOIN categories c ON c.id = s.parent_category_id
            WHERE s.parent_category_id = ? AND s.user_id = ?
            """,
            (parent_category_id, user_id),
        )
    else:
        c.execute(
            """
            SELECT s.*, c.name as parent_name, c.type as parent_type
            FROM subcategories s
            JOIN categories c ON c.id = s.parent_category_id
            WHERE s.user_id = ?
            """,
            (user_id,),
        )
    subcategories = c.fetchall()
    conn.close()
    return subcategories


def update_subcategory(user_id, subcategory_id, new_name, new_parent_category_id=None):
    """Modifie une sous-catégorie de l'utilisateur."""
    conn = get_connection()
    c = conn.cursor()
    if new_parent_category_id:
        c.execute(
            "UPDATE subcategories SET name = ?, parent_category_id = ? WHERE id = ? AND user_id = ?",
            (new_name, new_parent_category_id, subcategory_id, user_id),
        )
    else:
        c.execute(
            "UPDATE subcategories SET name = ? WHERE id = ? AND user_id = ?",
            (new_name, subcategory_id, user_id),
        )
    conn.commit()
    conn.close()
