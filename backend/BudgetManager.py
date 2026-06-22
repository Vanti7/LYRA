from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty, QVariant
from backend.db import init_db
from backend.categories import add_category, update_category, delete_category
from backend.services.budget_service import BudgetService


class BudgetManager(QObject):
    """Façade Qt/QML pour le budget.

    Depuis la Phase 0 de la migration web (cf docs/MIGRATION_WEB.md), toute la
    logique d'accès aux données vit dans `BudgetService` (Python pur). Cette
    classe ne garde que ce qui est propre à Qt : le cache exposé à QML, les
    signaux de rafraîchissement et la tolérance aux erreurs (try/except + log)
    pour ne jamais faire planter l'UI desktop.
    """

    dataChanged = pyqtSignal()
    transactionChanged = pyqtSignal()
    savingsChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        init_db()
        self._service = BudgetService()
        self._transactions = []
        self._savings = self._service.get_savings()
        self._refresh_cache()

    def _refresh_cache(self):
        """Rafraîchit le cache depuis la base de données."""
        self._transactions = self._service.load_transactions()
        self._savings = self._service.get_savings()
        self.dataChanged.emit()
        self.transactionChanged.emit()
        self.savingsChanged.emit()

    @pyqtSlot(result=QVariant)
    def get_transactions(self):
        """Return list of all transactions for QML."""
        return self._transactions

    @pyqtSlot(str, float, str, str)
    def add_income(self, label, amount, category, date=None):
        try:
            self._service.add_income(label, amount, category, date)
            print(f"Revenu ajouté : {label}, {amount}€, {category}, date: {date}")
            self._refresh_cache()
        except Exception as e:
            print(f"Erreur lors de l'ajout du revenu : {e}")

    @pyqtSlot(str, float, str, str)
    def add_expense(self, label, amount, category, date=None):
        try:
            self._service.add_expense(label, amount, category, date)
            print(f"Dépense ajoutée : {label}, {amount}€, {category}, date: {date}")
            self._refresh_cache()
        except Exception as e:
            print(f"Erreur lors de l'ajout de la dépense : {e}")

    @pyqtSlot()
    def reset_data(self):
        """Clear all data from the transactions table."""
        try:
            self._service.reset_data()
            print("Données réinitialisées")
            self._refresh_cache()
        except Exception as e:
            print(f"Erreur lors de la réinitialisation des données : {e}")

    @pyqtSlot(result=float)
    def get_total_income(self):
        try:
            return self._service.get_total_income()
        except Exception as e:
            print(f"Erreur lors du calcul du total des revenus : {e}")
            return 0.0

    @pyqtSlot(result=float)
    def get_total_expenses(self):
        try:
            return self._service.get_total_expenses()
        except Exception as e:
            print(f"Erreur lors du calcul du total des dépenses : {e}")
            return 0.0

    @pyqtSlot(result=float)
    def get_total_savings(self):
        """Calcule le total de l'épargne (dépôts - retraits)."""
        try:
            return self._service.get_total_savings()
        except Exception as e:
            print(f"Erreur lors du calcul du total de l'épargne : {e}")
            return 0.0

    @pyqtSlot(result=float)
    def get_balance(self):
        """Calcule le solde disponible (revenus - dépenses)."""
        return self.get_total_income() - self.get_total_expenses()

    @pyqtProperty(QVariant, notify=dataChanged)
    def transactions(self):
        return self._transactions

    @pyqtSlot(str, str)
    def add_category(self, name, type_):
        add_category(name, type_)
        self.dataChanged.emit()

    @pyqtSlot(int, str, str)
    def update_category(self, category_id, new_name, new_type):
        update_category(category_id, new_name, new_type)
        self.dataChanged.emit()

    @pyqtSlot(int)
    def delete_category(self, category_id):
        delete_category(category_id)
        self.dataChanged.emit()

    @pyqtSlot(float)
    def update_savings(self, amount):
        """Update savings amount."""
        self._service.update_savings(amount)
        self._savings = self._service.get_savings()
        self.savingsChanged.emit()
        self.dataChanged.emit()

    @pyqtSlot(float)
    def set_savings_target(self, target):
        """Set savings target amount."""
        self._service.set_savings_target(target)
        self._savings = self._service.get_savings()
        self.savingsChanged.emit()
        self.dataChanged.emit()

    @pyqtProperty(float, notify=savingsChanged)
    def savings_amount(self):
        """Return current savings amount."""
        return self._savings.get("amount", 0)

    @pyqtProperty(float, notify=savingsChanged)
    def savings_target(self):
        """Return savings target amount."""
        return self._savings.get("target_amount", 0)
