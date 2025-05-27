from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty, QVariant
from ..db import get_connection

class ChartDataProvider(QObject):
    """Fournit les données pour les graphiques de l'application."""
    
    # Signaux pour notifier les changements de données
    expensesByCategoryChanged = pyqtSignal()  # Changé de 'QVariantList' à signal simple
    monthlyDataChanged = pyqtSignal()  # Changé de 'QVariantList' à signal simple
    balanceDataChanged = pyqtSignal()  # Changé de 'QVariantList' à signal simple
    dataChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._expenses_by_category = []
        self._monthly_data = []
        self._balance_data = []
        self.refresh_data()

    @pyqtProperty('QVariantList', notify=expensesByCategoryChanged)
    def expensesByCategory(self):
        return self._expenses_by_category

    @pyqtProperty('QVariantList', notify=monthlyDataChanged)
    def monthlyData(self):
        return self._monthly_data

    @pyqtProperty('QVariantList', notify=balanceDataChanged)
    def balanceData(self):
        return self._balance_data

    def _fetch_expenses_by_category(self):
        """Récupère les dépenses groupées par catégorie."""
        conn = get_connection()
        try:
            c = conn.cursor()
            # D'abord, récupérer toutes les catégories de dépenses
            c.execute("""
                SELECT c.name, COALESCE(SUM(e.amount), 0) as total
                FROM categories c
                LEFT JOIN (
                    SELECT category, amount 
                    FROM expenses 
                    WHERE category IS NOT NULL
                ) e ON e.category = c.name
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
        conn = get_connection()
        try:
            c = conn.cursor()
            
            # Récupérer tous les mois où il y a des transactions
            c.execute("""
                WITH RECURSIVE 
                dates(date) AS (
                    SELECT MIN(date(updated_at, 'start of month'))
                    FROM (SELECT updated_at FROM expenses UNION SELECT updated_at FROM incomes)
                    UNION ALL
                    SELECT date(date, '+1 month')
                    FROM dates
                    WHERE date < (
                        SELECT MAX(date(updated_at, 'start of month'))
                        FROM (SELECT updated_at FROM expenses UNION SELECT updated_at FROM incomes)
                    )
                )
                SELECT strftime('%Y-%m', date) as month,
                       COALESCE((
                           SELECT SUM(amount)
                           FROM incomes
                           WHERE strftime('%Y-%m', updated_at) = strftime('%Y-%m', dates.date)
                       ), 0) as income,
                       COALESCE((
                           SELECT SUM(amount)
                           FROM expenses
                           WHERE strftime('%Y-%m', updated_at) = strftime('%Y-%m', dates.date)
                       ), 0) as expenses,
                       COALESCE((
                           SELECT SUM(amount)
                           FROM incomes
                           WHERE strftime('%Y-%m', updated_at) = strftime('%Y-%m', dates.date)
                       ), 0) - COALESCE((
                           SELECT SUM(amount)
                           FROM expenses
                           WHERE strftime('%Y-%m', updated_at) = strftime('%Y-%m', dates.date)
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
            
            return result if result else [{
                "month": "2025-05",
                "income": 0.0,
                "expenses": 0.0,
                "balance": 0.0
            }]  # Retourner au moins un mois si aucune donnée
        finally:
            conn.close()

    @pyqtSlot()
    def refresh_data(self):
        """Rafraîchit toutes les données des graphiques."""
        try:
            new_expenses = self._fetch_expenses_by_category()
            new_monthly = self._fetch_monthly_data()
            new_balance = [{"month": m["month"], "balance": m["balance"]} 
                         for m in new_monthly]
            
            if new_expenses != self._expenses_by_category:
                self._expenses_by_category = new_expenses
                self.expensesByCategoryChanged.emit()
            
            if new_monthly != self._monthly_data:
                self._monthly_data = new_monthly
                self.monthlyDataChanged.emit()
            
            if new_balance != self._balance_data:
                self._balance_data = new_balance
                self.balanceDataChanged.emit()
            
            self.dataChanged.emit()
        except Exception as e:
            print(f"Erreur lors du rafraîchissement des données des graphiques : {e}")
