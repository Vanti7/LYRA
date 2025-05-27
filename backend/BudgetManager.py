import sqlite3
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty, QVariant
from backend.db import get_connection, init_db
from backend.models.income import Income
from backend.models.expense import Expense
from backend.categories import add_category, update_category, delete_category

class BudgetManager(QObject):
    dataChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        # Initialize database and cache
        init_db()
        self._incomes = []
        self._expenses = []
        self._refresh_cache()

    def _refresh_cache(self):
        # Load from models into internal cache
        self._incomes = Income.all()
        self._expenses = Expense.all()
        # Notify UI
        self.dataChanged.emit()

    # ----- Slots exposed to QML -----

    @pyqtSlot(result=QVariant)
    def get_incomes(self):
        """Return list of incomes for QML."""
        return self._incomes

    @pyqtSlot(result=QVariant)
    def get_expenses(self):
        """Return list of expenses for QML."""
        return self._expenses

    @pyqtSlot(str, float, str)
    def add_income(self, label, amount, category):
        Income.create(label, amount, category)
        self._refresh_cache()

    @pyqtSlot(int, str, float, str)
    def update_income(self, id_, label, amount, category):
        Income.update(id_, label, amount, category)
        self._refresh_cache()

    @pyqtSlot(int)
    def delete_income(self, id_):
        Income.delete(id_)
        self._refresh_cache()

    @pyqtSlot(str, float, str)
    def add_expense(self, label, amount, category):
        Expense.create(label, amount, category)
        self._refresh_cache()

    @pyqtSlot(int, str, float, str)
    def update_expense(self, id_, label, amount, category):
        Expense.update(id_, label, amount, category)
        self._refresh_cache()

    @pyqtSlot(int)
    def delete_expense(self, id_):
        Expense.delete(id_)
        self._refresh_cache()

    @pyqtSlot()
    def reset_data(self):
        """Clear all data from both tables."""
        conn = get_connection()
        c = conn.cursor()
        c.execute("DELETE FROM incomes")
        c.execute("DELETE FROM expenses")
        conn.commit()
        conn.close()
        self._refresh_cache()

    @pyqtSlot(result=float)
    def get_total_income(self):
        return sum(item['amount'] for item in self._incomes)

    @pyqtSlot(result=float)
    def get_total_expenses(self):
        return sum(item['amount'] for item in self._expenses)

    @pyqtSlot(result=float)
    def get_balance(self):
        return self.get_total_income() - self.get_total_expenses()

    @pyqtProperty(QVariant, notify=dataChanged)
    def incomes(self):
        return self._incomes

    @pyqtProperty(QVariant, notify=dataChanged)
    def expenses(self):
        return self._expenses

    @pyqtSlot(str, str)
    def add_category(self, name, type_):
        add_category(name, type_)

    @pyqtSlot(int, str, str)
    def update_category(self, category_id, new_name, new_type):
        update_category(category_id, new_name, new_type)

    @pyqtSlot(int)
    def delete_category(self, category_id):
        delete_category(category_id)
