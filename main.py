# main.py
import sys
import os
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Fusion"
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


from PyQt6.QtWidgets import QApplication
from PyQt6.QtQml import QQmlApplicationEngine
from backend.BudgetManager import BudgetManager


app = QApplication(sys.argv)
engine = QQmlApplicationEngine()

budgetManager = BudgetManager()
engine.rootContext().setContextProperty("budgetManager", budgetManager)

engine.load("ui/main.qml")

if not engine.rootObjects():
    sys.exit(-1)

sys.exit(app.exec())
