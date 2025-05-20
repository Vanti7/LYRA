# backend.py
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty
import json
import os

class BudgetManager(QObject):
    dataChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._data_file = "data.json"
        self._salary = 0
        self._expenses = 0
        self.load_data()

    def load_data(self):
        if os.path.exists(self._data_file):
            with open(self._data_file, "r") as f:
                data = json.load(f)
                self._salary = data.get("salary", 0)
                self._expenses = data.get("expenses", 0)

    def save_data(self):
        with open(self._data_file, "w") as f:
            json.dump({"salary": self._salary, "expenses": self._expenses}, f)

    @pyqtProperty(int, notify=dataChanged)
    def salary(self):
        return self._salary

    @pyqtProperty(int, notify=dataChanged)
    def expenses(self):
        return self._expenses

    @pyqtProperty(int, notify=dataChanged)
    def remaining(self):
        return self._salary - self._expenses

    @pyqtSlot(int)
    def setSalary(self, value):
        self._salary = value
        self.save_data()
        self.dataChanged.emit()

    @pyqtSlot(int)
    def setExpenses(self, value):
        self._expenses = value
        self.save_data()
        self.dataChanged.emit()
