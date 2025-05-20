# main.py

import os
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Fusion"

import sys
from PyQt6.QtCore import QUrl, QObject, QVariant
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtQml import QQmlApplicationEngine, QQmlContext
from backend import BudgetManager

if __name__ == "__main__":
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Pour Windows DPI

    app = QGuiApplication(sys.argv)

    engine = QQmlApplicationEngine()

    manager = BudgetManager()
    engine.rootContext().setContextProperty("budgetManager", manager)

    engine.load(QUrl("ui/main.qml"))
    if not engine.rootObjects():
        sys.exit(-1)

    sys.exit(app.exec())

