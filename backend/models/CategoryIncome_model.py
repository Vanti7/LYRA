from PyQt6.QtCore import QAbstractListModel, Qt, QModelIndex, QVariant
from backend.db import get_connection

class CategoryIncomeModel(QAbstractListModel):
    """
    Modèle Qt pour exposer les revenus à QML.
    """
    ID_ROLE = Qt.ItemDataRole.UserRole + 1
    LABEL_ROLE = Qt.ItemDataRole.UserRole + 2
    AMOUNT_ROLE = Qt.ItemDataRole.UserRole + 3
    CATEGORY_ROLE = Qt.ItemDataRole.UserRole + 4
    UPDATED_AT_ROLE = Qt.ItemDataRole.UserRole + 5

    def __init__(self, parent=None):
        super().__init__(parent)
        self._incomes = self._fetch_incomes()

    def _fetch_incomes(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM incomes ORDER BY updated_at DESC")
        rows = c.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def rowCount(self, parent=QModelIndex()):
        return len(self._incomes)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return QVariant()
        income = self._incomes[index.row()]
        if role == self.ID_ROLE:
            return income["id"]
        if role == self.LABEL_ROLE:
            return income["label"]
        if role == self.AMOUNT_ROLE:
            return income["amount"]
        if role == self.CATEGORY_ROLE:
            return income["category"]
        if role == self.UPDATED_AT_ROLE:
            return income["updated_at"]
        return QVariant()

    def roleNames(self):
        return {
            self.ID_ROLE: b"id",
            self.LABEL_ROLE: b"label",
            self.AMOUNT_ROLE: b"amount",
            self.CATEGORY_ROLE: b"category",
            self.UPDATED_AT_ROLE: b"updated_at",
        }

    def refresh(self):
        self.beginResetModel()
        self._incomes = self._fetch_incomes()
        self.endResetModel()