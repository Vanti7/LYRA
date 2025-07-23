# main.py
import sys
import os
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Fusion"
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtQml import QQmlApplicationEngine, qmlRegisterType
from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal, QAbstractListModel, Qt, pyqtSlot, QDir
from backend.BudgetManager import BudgetManager
from backend.models.category_model import CategoryModel
from backend.models.transaction_model import TransactionModel, create_transactions_table
from backend.models.chart_data import ChartDataProvider
from backend.categories import create_categories_table
from backend.analysis.spending_analyzer_model import SpendingAnalyzerModel
from backend.models.subcategory_model import SubcategoryModel
from backend.BankManager import BankManager


class AllCategoriesModel(QAbstractListModel):
    def __init__(self, income_model, expense_model):
        super().__init__()
        self._income_model = income_model
        self._expense_model = expense_model
        self._categories = [{"name": "Toutes catégories"}]
        self._update_categories()

        # Connexion des signaux pour la mise à jour automatique
        self._income_model.dataChanged.connect(self._update_categories)
        self._expense_model.dataChanged.connect(self._update_categories)

    def _update_categories(self):
        self.beginResetModel()
        # Récupérer toutes les catégories
        income_categories = []
        expense_categories = []
        
        # Parcourir les modèles pour obtenir toutes les catégories
        for i in range(self._income_model.rowCount()):
            idx = self._income_model.index(i, 0)
            name = self._income_model.data(idx, self._income_model.NAME_ROLE)
            income_categories.append({"name": name})
            
        for i in range(self._expense_model.rowCount()):
            idx = self._expense_model.index(i, 0)
            name = self._expense_model.data(idx, self._expense_model.NAME_ROLE)
            expense_categories.append({"name": name})

        self._categories = [{"name": "Toutes catégories"}] + income_categories + expense_categories
        self.endResetModel()

    def rowCount(self, parent=None):
        return len(self._categories)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None

        if role == Qt.ItemDataRole.DisplayRole or role == Qt.ItemDataRole.UserRole:
            return self._categories[index.row()]["name"]

        return None

    def roleNames(self):
        return {
            Qt.ItemDataRole.DisplayRole: b"name",
            Qt.ItemDataRole.UserRole: b"name"
        }


app = QApplication(sys.argv)
class ApplicationData(QObject):
    # Signaux pour notifier les changements
    dataChanged = pyqtSignal()
    modelsReady = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        print("ApplicationData: Début de l'initialisation...")
        self._models_initialized = False
        
        # Initialisation des modèles
        self._budget_manager = BudgetManager()
        self._category_income_model = CategoryModel(type_="revenu")
        self._category_expense_model = CategoryModel(type_="depense")
        self._transaction_model = TransactionModel()
        self._chart_provider = ChartDataProvider()
        self._bank_manager = BankManager()
        self._spending_analyzer = SpendingAnalyzerModel()
        
        # Créer le modèle de toutes les catégories après les autres modèles
        self._all_categories_model = AllCategoriesModel(
            self._category_income_model,
            self._category_expense_model
        )
        
        # Connexion des signaux dans l'ordre approprié
        self._chart_provider.initialized.connect(self._check_models_ready)
        self._budget_manager.dataChanged.connect(self._chart_provider.refresh_data)
        self._budget_manager.transactionChanged.connect(self._on_transaction_changed)
        self._budget_manager.dataChanged.connect(self._transaction_model.refresh_data)
        self._budget_manager.dataChanged.connect(self.dataChanged)
        self._transaction_model.transactionDeleted.connect(self._on_transaction_deleted)
        
        print("ApplicationData: Forçage du rafraîchissement initial...")
        # Forcer un rafraîchissement initial
        self._budget_manager.dataChanged.emit()

    def _check_models_ready(self):
        print("ApplicationData: Vérification de l'état des modèles...")
        if not self._models_initialized:
            if (self._category_income_model and 
                self._category_expense_model and 
                self._transaction_model and 
                self._chart_provider):
                self._models_initialized = True
                print("ApplicationData: Tous les modèles sont initialisés, émission du signal modelsReady")
                self.modelsReady.emit()
            else:
                print("ApplicationData: Certains modèles ne sont pas encore prêts")

    def _on_transaction_deleted(self):
        # Mettre à jour les graphiques et autres composants
        self._chart_provider.refresh_data()
        self._budget_manager.dataChanged.emit()
        self.dataChanged.emit()

    def _on_transaction_changed(self):
        print("Transaction modifiée, mise à jour des graphiques...")
        self._chart_provider.refresh_data()
        self._transaction_model.refresh_data()
        self.dataChanged.emit()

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

    @pyqtProperty('QVariant', constant=True)
    def transactionModel(self):
        return self._transaction_model

    @pyqtProperty('QVariant', constant=True)
    def allCategoriesModel(self):
        return self._all_categories_model

    @pyqtProperty('QVariant', constant=True)
    def bankManager(self):
        return self._bank_manager

    @pyqtProperty('QVariant', constant=True)
    def spendingAnalyzer(self):
        return self._spending_analyzer

    # Propriétés calculées pour QML
    @pyqtProperty(float, notify=dataChanged)
    def totalIncome(self):
        """Return total income."""
        return self.budgetManager.get_total_income()

    @pyqtProperty(float, notify=dataChanged)
    def totalExpenses(self):
        """Return total expenses."""
        return self.budgetManager.get_total_expenses()

    @pyqtProperty(float, notify=dataChanged)
    def balance(self):
        """Return current balance."""
        return self.budgetManager.get_balance()

    @pyqtProperty(float, notify=dataChanged)
    def total_savings(self):
        """Return total savings."""
        return self.budgetManager.get_total_savings()

    @pyqtProperty(float, notify=dataChanged)
    def savings_target(self):
        """Return savings target amount."""
        return self.budgetManager.savings_target

    @pyqtSlot(float)
    def set_savings_target(self, target):
        """Set savings target amount."""
        self.budgetManager.set_savings_target(target)

engine = QQmlApplicationEngine()

# Initialiser la base de données
create_categories_table()
create_transactions_table()

# Créer et exposer les données de l'application
app_data = ApplicationData()

# Définir le chemin des composants QML
components_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui/components")
engine.addImportPath(os.path.dirname(components_path))
engine.addImportPath(components_path)

# Exposer les données à QML
engine.rootContext().setContextProperty("applicationData", app_data)

# Enregistrer les types pour QML
qmlRegisterType(SubcategoryModel, "App", 1, 0, "SubcategoryModel")

# Charger le QML
qml_url = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui/main.qml")
engine.load(qml_url)

if not engine.rootObjects():
    sys.exit(-1)

sys.exit(app.exec())
