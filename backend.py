import sqlite3
from datetime import datetime
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, QVariant

DB_FILE = "budget.db"

class BudgetManager(QObject):
    # Signal emitted when data changes
    dataChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._init_db()
        self._load_cache()

    def _init_db(self):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        # Create tables if missing, with updated_at
        c.execute("""
            CREATE TABLE IF NOT EXISTS incomes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                amount REAL NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                amount REAL NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        # Ensure updated_at exists for old schema
        for table in ("incomes", "expenses"):
            try:
                c.execute(f"ALTER TABLE {table} ADD COLUMN updated_at TEXT NOT NULL DEFAULT ''")
            except sqlite3.OperationalError:
                pass
        conn.commit()
        conn.close()

    def _load_cache(self):
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT id, label, amount, updated_at FROM incomes")
        self._incomes = [dict(row) for row in c.fetchall()]
        c.execute("SELECT id, label, amount, updated_at FROM expenses")
        self._expenses = [dict(row) for row in c.fetchall()]
        conn.close()

    def _now(self):
        return datetime.utcnow().isoformat()

    # ===== Exposés à QML =====

    @pyqtSlot(result=QVariant)
    def get_incomes(self):
        return self._incomes

    @pyqtSlot(result=QVariant)
    def get_expenses(self):
        return self._expenses

    @pyqtSlot(str, float)
    def add_income(self, label, amount):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(
            "INSERT INTO incomes (label, amount, updated_at) VALUES (?, ?, ?)",
            (label, amount, self._now())
        )
        conn.commit()
        conn.close()
        self._load_cache()
        self.dataChanged.emit()

    @pyqtSlot(int, str, float)
    def update_income(self, row_id, label, amount):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(
            "UPDATE incomes SET label = ?, amount = ?, updated_at = ? WHERE id = ?",
            (label, amount, self._now(), row_id)
        )
        conn.commit()
        conn.close()
        self._load_cache()
        self.dataChanged.emit()

    @pyqtSlot(int)
    def delete_income(self, row_id):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("DELETE FROM incomes WHERE id = ?", (row_id,))
        conn.commit()
        conn.close()
        self._load_cache()
        self.dataChanged.emit()

    @pyqtSlot(str, float)
    def add_expense(self, label, amount):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(
            "INSERT INTO expenses (label, amount, updated_at) VALUES (?, ?, ?)",
            (label, amount, self._now())
        )
        conn.commit()
        conn.close()
        self._load_cache()
        self.dataChanged.emit()

    @pyqtSlot(int, str, float)
    def update_expense(self, row_id, label, amount):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(
            "UPDATE expenses SET label = ?, amount = ?, updated_at = ? WHERE id = ?",
            (label, amount, self._now(), row_id)
        )
        conn.commit()
        conn.close()
        self._load_cache()
        self.dataChanged.emit()

    @pyqtSlot(int)
    def delete_expense(self, row_id):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("DELETE FROM expenses WHERE id = ?", (row_id,))
        conn.commit()
        conn.close()
        self._load_cache()
        self.dataChanged.emit()

    @pyqtSlot()
    def reset_data(self):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("DELETE FROM incomes")
        c.execute("DELETE FROM expenses")
        conn.commit()
        conn.close()
        self._load_cache()
        self.dataChanged.emit()

    @pyqtSlot(result=float)
    def get_total_income(self):
        return sum(item['amount'] for item in self._incomes)

    @pyqtSlot(result=float)
    def get_total_expenses(self):
        return sum(item['amount'] for item in self._expenses)

    @pyqtSlot(result=float)
    def get_balance(self):
        return self.get_total_income() - self.get_total_expenses()
