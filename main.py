# main.py

import os
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Fusion"

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtCore import QUrl
from backend import BudgetManager


app = QApplication(sys.argv)
engine = QQmlApplicationEngine()

manager = BudgetManager()
engine.rootContext().setContextProperty("budgetManager", manager)

engine.load(QUrl.fromLocalFile("ui/main.qml"))
if not engine.rootObjects():
    sys.exit(-1)
sys.exit(app.exec())
