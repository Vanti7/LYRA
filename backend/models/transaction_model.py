from PyQt6.QtCore import Qt, QAbstractListModel, QModelIndex, pyqtSignal, pyqtSlot, QDateTime
from datetime import datetime, timedelta
import sqlite3

def create_transactions_table():
    conn = sqlite3.connect('budget.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

class TransactionModel(QAbstractListModel):
    # Signal pour notifier les changements de données
    dataChanged = pyqtSignal()
    # Signal pour notifier la suppression d'une transaction
    transactionDeleted = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self._transactions = []
        self._filter_text = ""
        self._type_filter = 0  # 0: All, 1: Income, 2: Expenses
        self._category_filter = ""
        self._period_filter = 0  # 0: This month, 1: Last 3 months, 2: This year, 3: All
        self._page_size = 20
        self._current_page = 1
        create_transactions_table()  # Créer la table si elle n'existe pas
        self.refresh_data()

    def roleNames(self):
        return {
            Qt.ItemDataRole.UserRole + 1: b'id',
            Qt.ItemDataRole.UserRole + 2: b'date',
            Qt.ItemDataRole.UserRole + 3: b'type',
            Qt.ItemDataRole.UserRole + 4: b'label',
            Qt.ItemDataRole.UserRole + 5: b'amount',
            Qt.ItemDataRole.UserRole + 6: b'category'
        }

    def data(self, index, role):
        if not index.isValid():
            return None

        if role == Qt.ItemDataRole.UserRole + 1:
            return self._transactions[index.row()]['id']
        elif role == Qt.ItemDataRole.UserRole + 2:
            # Convertir la date en QDateTime pour QML
            date_str = self._transactions[index.row()]['date']
            date = datetime.strptime(date_str, '%Y-%m-%d')
            return QDateTime(date)
        elif role == Qt.ItemDataRole.UserRole + 3:
            return self._transactions[index.row()]['type']
        elif role == Qt.ItemDataRole.UserRole + 4:
            return self._transactions[index.row()]['label']
        elif role == Qt.ItemDataRole.UserRole + 5:
            return self._transactions[index.row()]['amount']
        elif role == Qt.ItemDataRole.UserRole + 6:
            return self._transactions[index.row()]['category']

        return None

    def rowCount(self, parent=QModelIndex()):
        return len(self._transactions)

    @pyqtSlot(str)
    def setFilter(self, text):
        self._filter_text = text
        self._current_page = 1
        self.refresh_data()

    @pyqtSlot(int)
    def setTypeFilter(self, type_filter):
        self._type_filter = type_filter
        self._current_page = 1
        self.refresh_data()

    @pyqtSlot(str)
    def setCategoryFilter(self, category):
        self._category_filter = category
        self._current_page = 1
        self.refresh_data()

    @pyqtSlot(int)
    def setPeriodFilter(self, period):
        self._period_filter = period
        self._current_page = 1
        self.refresh_data()

    def get_period_date_filter(self):
        today = datetime.now()
        if self._period_filter == 0:  # This month
            start_date = today.replace(day=1)
        elif self._period_filter == 1:  # Last 3 months
            start_date = today - timedelta(days=90)
        elif self._period_filter == 2:  # This year
            start_date = today.replace(month=1, day=1)
        else:  # All
            return ""
        
        return f" AND date >= '{start_date.strftime('%Y-%m-%d')}'"

    def refresh_data(self):
        self.beginResetModel()
        
        conn = sqlite3.connect('budget.db')
        cursor = conn.cursor()
        
        # Construire la requête SQL avec les filtres
        query = """
            SELECT id, date, type, label, amount, category
            FROM transactions
            WHERE 1=1
        """
        
        # Ajouter les conditions de filtrage
        if self._filter_text:
            query += f" AND (label LIKE '%{self._filter_text}%' OR category LIKE '%{self._filter_text}%')"
        
        if self._type_filter == 1:
            query += " AND type = 'income'"
        elif self._type_filter == 2:
            query += " AND type = 'expense'"
            
        if self._category_filter and self._category_filter != "Toutes catégories":
            query += f" AND category = '{self._category_filter}'"
            
        query += self.get_period_date_filter()
        
        # Ajouter le tri et la pagination
        offset = (self._current_page - 1) * self._page_size
        query += f" ORDER BY date DESC LIMIT {self._page_size} OFFSET {offset}"
        
        cursor.execute(query)
        self._transactions = [
            {
                'id': row[0],
                'date': row[1],
                'type': row[2],
                'label': row[3],
                'amount': row[4],
                'category': row[5]
            }
            for row in cursor.fetchall()
        ]
        
        # Obtenir le nombre total de transactions pour la pagination
        count_query = f"""
            SELECT COUNT(*) FROM transactions 
            WHERE 1=1 
            {' AND type = "income"' if self._type_filter == 1 else ''}
            {' AND type = "expense"' if self._type_filter == 2 else ''}
            {f" AND category = '{self._category_filter}'" if self._category_filter and self._category_filter != "Toutes catégories" else ''}
            {self.get_period_date_filter()}
        """
        cursor.execute(count_query)
        self._total_count = cursor.fetchone()[0]
        
        conn.close()
        self.endResetModel()

    @pyqtSlot(int)
    def removeTransaction(self, transaction_id):
        conn = sqlite3.connect('budget.db')
        cursor = conn.cursor()
        try:
            # Vérifier si la transaction existe avant de la supprimer
            cursor.execute("SELECT id FROM transactions WHERE id = ?", (transaction_id,))
            if cursor.fetchone():
                cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
                conn.commit()
                print(f"Transaction {transaction_id} supprimée avec succès")
                # Émettre le signal de suppression
                self.transactionDeleted.emit()
                # Rafraîchir les données
                self.refresh_data()
            else:
                print(f"Transaction {transaction_id} non trouvée")
        except sqlite3.Error as e:
            print(f"Erreur lors de la suppression de la transaction {transaction_id}: {e}")
        finally:
            conn.close()

    @property
    def totalCount(self):
        return self._total_count

    @property
    def totalPages(self):
        return (self._total_count + self._page_size - 1) // self._page_size

    @property
    def currentPage(self):
        return self._current_page

    @pyqtSlot()
    def previousPage(self):
        if self._current_page > 1:
            self._current_page -= 1
            self.refresh_data()

    @pyqtSlot()
    def nextPage(self):
        if self._current_page < self.totalPages:
            self._current_page += 1
            self.refresh_data() 