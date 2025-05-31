import sqlite3
from datetime import datetime
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty, QVariant
from backend.db import get_connection, init_db
from backend.models.income import Income
from backend.models.expense import Expense
from backend.categories import add_category, update_category, delete_category

class BudgetManager(QObject):
    dataChanged = pyqtSignal()
    transactionChanged = pyqtSignal()  # Nouveau signal pour les transactions
    savingsChanged = pyqtSignal()  # Signal pour l'épargne

    def __init__(self):
        super().__init__()
        # Initialize database and cache
        init_db()
        self._incomes = []
        self._expenses = []
        self._savings = self._get_savings()
        self._refresh_cache()

    def _refresh_cache(self):
        # Load from models into internal cache
        self._incomes = Income.all()
        self._expenses = Expense.all()
        self._savings = self._get_savings()
        # Notify UI
        self.dataChanged.emit()
        self.transactionChanged.emit()  # Émettre le signal pour les transactions
        self.savingsChanged.emit()

    def _get_savings(self):
        """Récupère les données d'épargne."""
        try:
            conn = get_connection()
            c = conn.cursor()
            c.execute("SELECT * FROM savings ORDER BY updated_at DESC LIMIT 1")
            row = c.fetchone()
            if row:
                return dict(row)
            else:
                # Si pas d'épargne, créer une entrée par défaut
                c.execute("""
                    INSERT INTO savings (amount, target_amount, description)
                    VALUES (0, 0, 'Épargne initiale')
                """)
                conn.commit()
                return {"amount": 0, "target_amount": 0, "description": "Épargne initiale"}
        finally:
            conn.close()

    # ----- Slots exposed to QML -----

    @pyqtSlot(result=QVariant)
    def get_incomes(self):
        """Return list of incomes for QML."""
        return self._incomes

    @pyqtSlot(result=QVariant)
    def get_expenses(self):
        """Return list of expenses for QML."""
        return self._expenses

    @pyqtSlot(result=QVariant)
    def get_savings(self):
        """Return savings data for QML."""
        return self._savings

    @pyqtSlot(str, float, str, str)
    def add_income(self, label, amount, category, date=None):
        try:
            conn = sqlite3.connect('budget.db')
            cursor = conn.cursor()
            
            # Utiliser la date fournie ou la date actuelle
            if date:
                date_str = date
            else:
                date_str = datetime.now().strftime('%Y-%m-%d')
                
            cursor.execute("""
                INSERT INTO transactions (date, type, label, amount, category)
                VALUES (?, 'income', ?, ?, ?)
            """, (date_str, label, amount, category))
            conn.commit()
            print(f"Revenu ajouté : {label}, {amount}€, {category}, date: {date_str}")
            self._refresh_cache()
        except Exception as e:
            print(f"Erreur lors de l'ajout du revenu : {e}")
        finally:
            conn.close()

    @pyqtSlot(int, str, float, str)
    def update_income(self, id_, label, amount, category):
        Income.update(id_, label, amount, category)
        self._refresh_cache()

    @pyqtSlot(int)
    def delete_income(self, id_):
        Income.delete(id_)
        self._refresh_cache()

    @pyqtSlot(str, float, str, str)
    def add_expense(self, label, amount, category, date=None):
        try:
            conn = sqlite3.connect('budget.db')
            cursor = conn.cursor()
            
            # Utiliser la date fournie ou la date actuelle
            if date:
                date_str = date
            else:
                date_str = datetime.now().strftime('%Y-%m-%d')
                
            cursor.execute("""
                INSERT INTO transactions (date, type, label, amount, category)
                VALUES (?, 'expense', ?, ?, ?)
            """, (date_str, label, amount, category))
            conn.commit()
            print(f"Dépense ajoutée : {label}, {amount}€, {category}, date: {date_str}")
            self._refresh_cache()
        except Exception as e:
            print(f"Erreur lors de l'ajout de la dépense : {e}")
        finally:
            conn.close()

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
        """Clear all data from the transactions table."""
        try:
            conn = sqlite3.connect('budget.db')
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transactions")
            conn.commit()
            print("Données réinitialisées")
            self._refresh_cache()
        except Exception as e:
            print(f"Erreur lors de la réinitialisation des données : {e}")
        finally:
            conn.close()

    @pyqtSlot(result=float)
    def get_total_income(self):
        try:
            conn = sqlite3.connect('budget.db')
            cursor = conn.cursor()
            # Inclure tous les revenus sauf les retraits d'épargne
            cursor.execute("""
                SELECT SUM(amount) 
                FROM transactions 
                WHERE type = 'income'
            """)
            total = cursor.fetchone()[0] or 0.0
            return float(total)
        except Exception as e:
            print(f"Erreur lors du calcul du total des revenus : {e}")
            return 0.0
        finally:
            conn.close()

    @pyqtSlot(result=float)
    def get_total_expenses(self):
        try:
            conn = sqlite3.connect('budget.db')
            cursor = conn.cursor()
            # Inclure toutes les dépenses sauf les retraits d'épargne
            cursor.execute("""
                SELECT SUM(amount) 
                FROM transactions 
                WHERE type = 'expense'
            """)
            total = cursor.fetchone()[0] or 0.0
            return float(total)
        except Exception as e:
            print(f"Erreur lors du calcul du total des dépenses : {e}")
            return 0.0
        finally:
            conn.close()

    @pyqtSlot(result=float)
    def get_total_savings(self):
        """Calcule le total de l'épargne (dépôts - retraits)."""
        try:
            conn = sqlite3.connect('budget.db')
            cursor = conn.cursor()
            cursor.execute("""
                SELECT SUM(CASE 
                    WHEN type = 'income' THEN amount 
                    WHEN type = 'expense' THEN -amount 
                    END) 
                FROM transactions 
                WHERE category = 'Epargne'
            """)
            total = cursor.fetchone()[0] or 0.0
            return float(total)
        except Exception as e:
            print(f"Erreur lors du calcul du total de l'épargne : {e}")
            return 0.0
        finally:
            conn.close()

    @pyqtSlot(result=float)
    def get_balance(self):
        """Calcule le solde disponible (revenus - dépenses)."""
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
        try:
            conn = get_connection()
            c = conn.cursor()
            c.execute("""
                INSERT INTO savings (amount, target_amount, description)
                VALUES (?, 
                    (SELECT target_amount FROM savings ORDER BY updated_at DESC LIMIT 1),
                    (SELECT description FROM savings ORDER BY updated_at DESC LIMIT 1)
                )
            """, (amount,))
            conn.commit()
            self._savings = self._get_savings()
            self.savingsChanged.emit()
            self.dataChanged.emit()
        finally:
            conn.close()

    @pyqtSlot(float)
    def set_savings_target(self, target):
        """Set savings target amount."""
        try:
            conn = get_connection()
            c = conn.cursor()
            c.execute("""
                INSERT INTO savings (amount, target_amount, description)
                VALUES (
                    (SELECT amount FROM savings ORDER BY updated_at DESC LIMIT 1),
                    ?,
                    (SELECT description FROM savings ORDER BY updated_at DESC LIMIT 1)
                )
            """, (target,))
            conn.commit()
            self._savings = self._get_savings()
            self.savingsChanged.emit()
            self.dataChanged.emit()
        finally:
            conn.close()

    @pyqtProperty(float, notify=savingsChanged)
    def savings_amount(self):
        """Return current savings amount."""
        return self._savings.get("amount", 0)

    @pyqtProperty(float, notify=savingsChanged)
    def savings_target(self):
        """Return savings target amount."""
        return self._savings.get("target_amount", 0)
