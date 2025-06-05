from PyQt6.QtCore import Qt, QAbstractListModel, QModelIndex, pyqtSignal, pyqtSlot, QDateTime
from datetime import datetime, timedelta
import sqlite3
from ..db import get_connection

def create_transactions_table():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            label TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

class TransactionModel(QAbstractListModel):
    ID_ROLE = Qt.ItemDataRole.UserRole + 1
    DATE_ROLE = Qt.ItemDataRole.UserRole + 2
    TYPE_ROLE = Qt.ItemDataRole.UserRole + 3
    LABEL_ROLE = Qt.ItemDataRole.UserRole + 4
    AMOUNT_ROLE = Qt.ItemDataRole.UserRole + 5
    CATEGORY_ROLE = Qt.ItemDataRole.UserRole + 6
    SUBCATEGORY_ROLE = Qt.ItemDataRole.UserRole + 7

    # Signal pour notifier les changements de données
    dataChanged = pyqtSignal()
    # Signal pour notifier la suppression d'une transaction
    transactionDeleted = pyqtSignal()
    
    def __init__(self, transaction_type=None, parent=None):
        super().__init__(parent)
        self._type = transaction_type
        self._transactions = self._fetch_transactions()
        self._filter_text = ""
        self._type_filter = 0  # 0: All, 1: Income, 2: Expenses
        self._category_filter = ""
        self._period_filter = 0  # 0: This month, 1: Last 3 months, 2: This year, 3: All
        self._page_size = 20
        self._current_page = 1
        create_transactions_table()  # Créer la table si elle n'existe pas
        self.refresh_data()

    def _fetch_transactions(self):
        conn = get_connection()
        c = conn.cursor()
        
        query = """
            SELECT id, date, type, label, amount, category, subcategory, created_at, updated_at
            FROM transactions
        """
        
        if self._type:
            query += " WHERE type = ?"
            c.execute(query, (self._type,))
        else:
            c.execute(query)
            
        rows = c.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def roleNames(self):
        return {
            self.ID_ROLE: b"id",
            self.DATE_ROLE: b"date",
            self.TYPE_ROLE: b"type",
            self.LABEL_ROLE: b"label",
            self.AMOUNT_ROLE: b"amount",
            self.CATEGORY_ROLE: b"category",
            self.SUBCATEGORY_ROLE: b"subcategory"
        }

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None

        transaction = self._transactions[index.row()]
        
        if role == self.ID_ROLE:
            return transaction["id"]
        elif role == self.DATE_ROLE:
            return transaction["date"]
        elif role == self.TYPE_ROLE:
            return transaction["type"]
        elif role == self.LABEL_ROLE:
            return transaction["label"]
        elif role == self.AMOUNT_ROLE:
            return transaction["amount"]
        elif role == self.CATEGORY_ROLE:
            return transaction["category"]
        elif role == self.SUBCATEGORY_ROLE:
            return transaction["subcategory"]
        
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
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Construire la requête SQL avec les filtres
        query = """
            SELECT id, date, type, label, amount, category, subcategory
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
                'category': row[5],
                'subcategory': row[6]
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
        conn = get_connection()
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

    @pyqtSlot()
    def refresh(self):
        self.beginResetModel()
        self._transactions = self._fetch_transactions()
        self.endResetModel()
        self.dataChanged.emit()

    @pyqtSlot(str, float, str, str)
    def add(self, label, amount, category, subcategory=None):
        conn = get_connection()
        c = conn.cursor()
        try:
            c.execute("""
                INSERT INTO transactions (date, type, label, amount, category, subcategory)
                VALUES (date('now'), ?, ?, ?, ?, ?)
            """, (self._type, label, amount, category, subcategory))
            conn.commit()
            self.refresh()
            return True
        except Exception as e:
            print(f"Erreur lors de l'ajout de la transaction : {e}")
            return False
        finally:
            conn.close()

    @pyqtSlot(int)
    def delete(self, transaction_id):
        conn = get_connection()
        c = conn.cursor()
        try:
            c.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
            conn.commit()
            self.refresh()
            return True
        except Exception as e:
            print(f"Erreur lors de la suppression de la transaction : {e}")
            return False
        finally:
            conn.close()

    @pyqtSlot(int, str, float, str, str)
    def update(self, transaction_id, label, amount, category, subcategory=None):
        """Met à jour une transaction existante."""
        conn = get_connection()
        c = conn.cursor()
        try:
            c.execute("""
                UPDATE transactions 
                SET label = ?, amount = ?, category = ?, subcategory = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (label, amount, category, subcategory, transaction_id))
            conn.commit()
            self.refresh()
            return True
        except Exception as e:
            print(f"Erreur lors de la mise à jour de la transaction : {e}")
            return False
        finally:
            conn.close()

    @pyqtSlot(int, str)
    def update_date(self, transaction_id, new_date):
        """Met à jour la date d'une transaction."""
        conn = get_connection()
        c = conn.cursor()
        try:
            c.execute("""
                UPDATE transactions 
                SET date = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (new_date, transaction_id))
            conn.commit()
            self.refresh()
            return True
        except Exception as e:
            print(f"Erreur lors de la mise à jour de la date : {e}")
            return False
        finally:
            conn.close() 