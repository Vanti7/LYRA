import json
import os
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, QVariant

class BudgetManager(QObject):
    dataChanged = pyqtSignal()

    def __init__(self, data_file='data.json'):
        super().__init__()
        self.data_file = data_file
        self.data = {"incomes": [], "expenses": []}
        self.load_data()

    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                try:
                    self.data = json.load(f)
                    # Ensure keys exist
                    self.data.setdefault('incomes', [])
                    self.data.setdefault('expenses', [])
                except json.JSONDecodeError:
                    self.data = {"incomes": [], "expenses": []}
        else:
            self.save_data()

    def save_data(self):
        with open(self.data_file, 'w') as f:
            json.dump(self.data, f, indent=4)
        self.dataChanged.emit()

    @pyqtSlot(str, float)
    def add_income(self, label, amount):
        """
        Adds a new income entry.
        """
        self.data['incomes'].append({"label": label, "amount": amount})
        self.save_data()

    @pyqtSlot(str, float)
    def add_expense(self, label, amount):
        """
        Adds a new expense entry.
        """
        self.data['expenses'].append({"label": label, "amount": amount})
        self.save_data()

    @pyqtSlot(int)
    def delete_income(self, index):
        """
        Deletes an income entry by index.
        """
        if 0 <= index < len(self.data['incomes']):
            self.data['incomes'].pop(index)
            self.save_data()

    @pyqtSlot(int)
    def delete_expense(self, index):
        """
        Deletes an expense entry by index.
        """
        if 0 <= index < len(self.data['expenses']):
            self.data['expenses'].pop(index)
            self.save_data()

    @pyqtSlot()
    def reset_data(self):
        """
        Resets all incomes and expenses.
        """
        self.data = {"incomes": [], "expenses": []}
        self.save_data()

    @pyqtSlot(result=QVariant)
    def get_incomes(self):
        """
        Returns the list of incomes.
        """
        return self.data['incomes']

    @pyqtSlot(result=QVariant)
    def get_expenses(self):
        """
        Returns the list of expenses.
        """
        return self.data['expenses']

    @pyqtSlot(result=float)
    def get_total_income(self):
        """
        Returns the total sum of incomes.
        """
        return sum(item['amount'] for item in self.data['incomes'])

    @pyqtSlot(result=float)
    def get_total_expenses(self):
        """
        Returns the total sum of expenses.
        """
        return sum(item['amount'] for item in self.data['expenses'])

    @pyqtSlot(result=float)
    def get_balance(self):
        """
        Returns the balance (total incomes - total expenses).
        """
        return self.get_total_income() - self.get_total_expenses()

    @pyqtSlot(int, str, float)
    def update_income(self, index, label, amount):
        """
        Updates an existing income entry.
        """
        if 0 <= index < len(self.data['incomes']):
            self.data['incomes'][index] = {"label": label, "amount": amount}
            self.save_data()

    @pyqtSlot(int, str, float)
    def update_expense(self, index, label, amount):
        """
        Updates an existing expense entry.
        """
        if 0 <= index < len(self.data['expenses']):
            self.data['expenses'][index] = {"label": label, "amount": amount}
            self.save_data()
