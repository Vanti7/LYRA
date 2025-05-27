from backend.db import get_connection

class Expense:
    @staticmethod
    def all():
        """Return list of all expenses as dicts."""
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT id, label, amount, category, updated_at FROM expenses ORDER BY updated_at DESC")
        rows = c.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def create(label, amount, category=None):
        """Insert a new expense."""
        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "INSERT INTO expenses (label, amount, category) VALUES (?, ?, ?)",
            (label, amount, category)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def update(id_, label, amount, category=None):
        """Update an existing expense by id."""
        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "UPDATE expenses SET label = ?, amount = ?, category = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (label, amount, category, id_)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def delete(id_):
        """Delete an expense by id."""
        conn = get_connection()
        c = conn.cursor()
        c.execute("DELETE FROM expenses WHERE id = ?", (id_,))
        conn.commit()
        conn.close()
