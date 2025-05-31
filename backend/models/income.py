from backend.db import get_connection

class Income:
    @staticmethod
    def all():
        """Return list of all incomes as dicts."""
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT id, label, amount, category, updated_at FROM incomes ORDER BY updated_at DESC")
        rows = c.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def create(label, amount, category=None):
        """Insert a new income."""
        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "INSERT INTO incomes (label, amount, category) VALUES (?, ?, ?)",
            (label, amount, category)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def update(id_, label, amount, category=None):
        """Update an existing income by id."""
        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "UPDATE incomes SET label = ?, amount = ?, category = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (label, amount, category, id_)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def delete(id_):
        """Delete an income by id."""
        conn = get_connection()
        c = conn.cursor()
        c.execute("DELETE FROM incomes WHERE id = ?", (id_,))
        conn.commit()
        conn.close()