# main.py
import sys
import os
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Fusion"
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal
from backend.BudgetManager import BudgetManager
from backend.models.category_model import CategoryModel
from backend.models.chart_data import ChartDataProvider
from backend.categories import create_categories_table


app = QApplication(sys.argv)
class ApplicationData(QObject):
    # Signaux pour notifier les changements
    dataChanged = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        # Initialisation des modèles
        self._budget_manager = BudgetManager()
        self._category_income_model = CategoryModel(type_="revenu")
        self._category_expense_model = CategoryModel(type_="depense")
        self._chart_provider = ChartDataProvider()
        
        # Connexion des signaux
        self._budget_manager.dataChanged.connect(self._chart_provider.refresh_data)
        self._budget_manager.dataChanged.connect(self.dataChanged)

    @pyqtProperty('QVariant', constant=True)
    def budgetManager(self):
        return self._budget_manager

    @pyqtProperty('QVariant', constant=True)
    def chartProvider(self):
        return self._chart_provider

    @pyqtProperty('QVariant', constant=True)
    def categoryIncomeModel(self):
        return self._category_income_model

    @pyqtProperty('QVariant', constant=True)
    def categoryExpenseModel(self):
        return self._category_expense_model

    @pyqtProperty(float, notify=dataChanged)
    def totalIncome(self):
        return self._budget_manager.get_total_income()

    @pyqtProperty(float, notify=dataChanged)
    def totalExpenses(self):
        return self._budget_manager.get_total_expenses()

    @pyqtProperty(float, notify=dataChanged)
    def balance(self):
        return self._budget_manager.get_balance()

engine = QQmlApplicationEngine()

# Initialiser la base de données
create_categories_table()

# Créer et exposer les données de l'application
app_data = ApplicationData()

# S'assurer que les données sont initialisées avant de les exposer
app_data.budgetManager
app_data.chartProvider
app_data.categoryIncomeModel
app_data.categoryExpenseModel

# Exposer les données à QML
engine.rootContext().setContextProperty("applicationData", app_data)

# Charger le QML
qml_url = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui/main.qml")
engine.load(qml_url)

if not engine.rootObjects():
    sys.exit(-1)

sys.exit(app.exec())
