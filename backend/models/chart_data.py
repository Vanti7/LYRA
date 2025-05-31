from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty, QVariant
import sqlite3

class ChartDataProvider(QObject):
    """Fournit les données pour les graphiques de l'application."""
    
    # Signaux pour notifier les changements
    dataChanged = pyqtSignal()
    initialized = pyqtSignal()
    monthlyDataChanged = pyqtSignal()
    expensesByCategoryChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        print("ChartDataProvider: Initialisation...")
        self._expenses_by_category = []
        self._monthly_data = []
        self._is_initialized = False
        # Initialisation immédiate
        self.initialize()

    def initialize(self):
        """Initialise les données et émet le signal initialized."""
        print("ChartDataProvider: Début de l'initialisation...")
        try:
            self.refresh_data()
            self._is_initialized = True
            print("ChartDataProvider: Initialisation terminée")
            print(f"ChartDataProvider: monthlyData: {len(self._monthly_data)} entrées")
            print(f"ChartDataProvider: expensesByCategory: {len(self._expenses_by_category)} entrées")
            self.initialized.emit()
        except Exception as e:
            print(f"ChartDataProvider: Erreur lors de l'initialisation: {e}")
            self._expenses_by_category = []
            self._monthly_data = []
            self._is_initialized = True
            self.initialized.emit()

    @pyqtProperty(list, notify=monthlyDataChanged)
    def monthlyData(self):
        return self._monthly_data

    @pyqtProperty(list, notify=expensesByCategoryChanged)
    def expensesByCategory(self):
        return self._expenses_by_category

    def _set_monthly_data(self, data):
        if self._monthly_data != data:
            print(f"ChartDataProvider: Mise à jour monthlyData ({len(data)} entrées)")
            self._monthly_data = data
            self.monthlyDataChanged.emit()
            self.dataChanged.emit()

    def _set_expenses_by_category(self, data):
        if self._expenses_by_category != data:
            print(f"ChartDataProvider: Mise à jour expensesByCategory ({len(data)} entrées)")
            self._expenses_by_category = data
            self.expensesByCategoryChanged.emit()
            self.dataChanged.emit()

    def _fetch_expenses_by_category(self):
        """Récupère les dépenses groupées par catégorie."""
        conn = sqlite3.connect('budget.db')
        try:
            c = conn.cursor()
            # Récupérer toutes les catégories de dépenses avec leurs montants
            c.execute("""
                SELECT c.name, COALESCE(SUM(t.amount), 0) as total
                FROM categories c
                LEFT JOIN (
                    SELECT category, amount 
                    FROM transactions 
                    WHERE type = 'expense'
                ) t ON t.category = c.name
                WHERE c.type = 'depense'
                GROUP BY c.name
                ORDER BY c.name
            """)
            result = [{"category": row[0], "amount": float(row[1])} for row in c.fetchall()]
            return result
        finally:
            conn.close()

    def _fetch_monthly_data(self):
        """Récupère les totaux mensuels de revenus et dépenses."""
        conn = sqlite3.connect('budget.db')
        try:
            c = conn.cursor()
            
            # Récupérer tous les mois où il y a des transactions
            c.execute("""
                WITH RECURSIVE 
                dates(date) AS (
                    SELECT MIN(date(date, 'start of month'))
                    FROM transactions
                    UNION ALL
                    SELECT date(date, '+1 month')
                    FROM dates
                    WHERE date < (
                        SELECT MAX(date(date, 'start of month'))
                        FROM transactions
                    )
                )
                SELECT strftime('%Y-%m', date) as month,
                       COALESCE((
                           SELECT SUM(amount)
                           FROM transactions
                           WHERE type = 'income' AND strftime('%Y-%m', date) = strftime('%Y-%m', dates.date)
                       ), 0) as income,
                       COALESCE((
                           SELECT SUM(amount)
                           FROM transactions
                           WHERE type = 'expense' AND strftime('%Y-%m', date) = strftime('%Y-%m', dates.date)
                       ), 0) as expenses,
                       COALESCE((
                           SELECT SUM(CASE WHEN type = 'income' THEN amount ELSE -amount END)
                           FROM transactions
                           WHERE strftime('%Y-%m', date) = strftime('%Y-%m', dates.date)
                       ), 0) as balance
                FROM dates
                ORDER BY date
            """)
            
            result = [{
                "month": row[0],
                "income": float(row[1]),
                "expenses": float(row[2]),
                "balance": float(row[3])
            } for row in c.fetchall()]
            
            # Si aucune donnée, retourner le mois courant avec des zéros
            if not result:
                c.execute("SELECT strftime('%Y-%m', 'now')")
                current_month = c.fetchone()[0]
                return [{
                    "month": current_month,
                    "income": 0.0,
                    "expenses": 0.0,
                    "balance": 0.0
                }]
            
            return result
        finally:
            conn.close()

    def _fetch_daily_data(self):
        """Récupère les données journalières du mois en cours."""
        conn = sqlite3.connect('budget.db')
        try:
            c = conn.cursor()
            
            # Récupérer les transactions du mois en cours, jour par jour
            c.execute("""
                WITH RECURSIVE 
                days(date) AS (
                    SELECT date('now', 'start of month')
                    UNION ALL
                    SELECT date(date, '+1 day')
                    FROM days
                    WHERE date < date('now', 'start of month', '+1 month', '-1 day')
                )
                SELECT days.date,
                       COALESCE((
                           SELECT SUM(amount)
                           FROM transactions
                           WHERE type = 'income' AND date = days.date
                       ), 0) as daily_income,
                       COALESCE((
                           SELECT SUM(amount)
                           FROM transactions
                           WHERE type = 'expense' AND date = days.date
                       ), 0) as daily_expenses,
                       COALESCE((
                           SELECT SUM(CASE WHEN type = 'income' THEN amount ELSE -amount END)
                           FROM transactions
                           WHERE date <= days.date AND strftime('%Y-%m', date) = strftime('%Y-%m', 'now')
                       ), 0) as cumulative_balance
                FROM days
                ORDER BY date
            """)
            
            result = [{
                "date": row[0],
                "income": float(row[1]),
                "expenses": float(row[2]),
                "balance": float(row[3])
            } for row in c.fetchall()]
            
            return result
        finally:
            conn.close()

    @pyqtSlot()
    def refresh_data(self):
        """Rafraîchit toutes les données des graphiques."""
        try:
            print("ChartDataProvider: Rafraîchissement des données...")
            new_expenses = self._fetch_expenses_by_category() or []
            new_monthly = self._fetch_monthly_data() or []
            new_daily = self._fetch_daily_data() or []
            
            print(f"ChartDataProvider: Nouvelles données:")
            print(f" - Données mensuelles: {len(new_monthly)} mois")
            print(f" - Données journalières: {len(new_daily)} jours")
            print(f" - Catégories de dépenses: {len(new_expenses)} catégories")
            
            # Émettre les signaux dans le bon ordre
            self._set_expenses_by_category(new_expenses)
            self._set_monthly_data(new_monthly)
            self._daily_data = new_daily
            
        except Exception as e:
            print(f"ChartDataProvider: Erreur lors du rafraîchissement: {e}")
            self._set_expenses_by_category([])
            self._set_monthly_data([])
            self._daily_data = []

    @pyqtProperty(list)
    def dailyData(self):
        return getattr(self, '_daily_data', [])
