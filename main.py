# main.py
import sys
import os
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Fusion"
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtQml import QQmlApplicationEngine
from backend.BudgetManager import BudgetManager
from backend.models.category_model import CategoryModel
from backend.categories import create_categories_table


app = QApplication(sys.argv)
engine = QQmlApplicationEngine()

budgetManager = BudgetManager()
engine.rootContext().setContextProperty("budgetManager", budgetManager)

create_categories_table()

categoryIncomeModel = CategoryModel(type_="revenu")
categoryExpenseModel = CategoryModel(type_="depense")

engine.rootContext().setContextProperty("CategoryIncome_model", categoryIncomeModel)
engine.rootContext().setContextProperty("CategoryExpense_model", categoryExpenseModel)

engine.load("ui/main.qml")

if not engine.rootObjects():
    sys.exit(-1)

sys.exit(app.exec())
