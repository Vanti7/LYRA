from PyQt6.QtCore import QAbstractListModel, Qt, QModelIndex, QVariant, pyqtSlot
from ..categories import get_categories

class CategoryModel(QAbstractListModel):
    """
    Modèle Qt pour exposer les catégories à QML.
    """
    ID_ROLE = Qt.ItemDataRole.UserRole + 1
    NAME_ROLE = Qt.ItemDataRole.UserRole + 2
    TYPE_ROLE = Qt.ItemDataRole.UserRole + 3

    def __init__(self, type_=None, parent=None):
        super().__init__(parent)
        self._type = type_
        self._categories = self._fetch_categories()

    def _fetch_categories(self):
        # get_categories retourne une liste de Row (sqlite3.Row)
        cats = get_categories(self._type)
        return [dict(row) for row in cats]

    def rowCount(self, parent=QModelIndex()):
        return len(self._categories)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return QVariant()
        category = self._categories[index.row()]
        if role == self.ID_ROLE:
            return category["id"]
        if role == self.NAME_ROLE or role == Qt.ItemDataRole.DisplayRole:
            return category["name"]
        if role == self.TYPE_ROLE:
            return category["type"]
        return QVariant()

    def roleNames(self):
        return {
            self.ID_ROLE: b"id",
            self.NAME_ROLE: b"name",
            self.TYPE_ROLE: b"type",
        }

    def rowCount(self, parent=QModelIndex()):
        print("rowCount called, nb:", len(self._categories))
        return len(self._categories)

    @pyqtSlot()
    def refresh(self):
        """Rafraîchit la liste des catégories depuis la base."""
        self.beginResetModel()
        self._categories = self._fetch_categories()
        self.endResetModel()

    @pyqtSlot(str)
    def add(self, name):
        """Ajoute une nouvelle catégorie."""
        from ..categories import add_category
        try:
            add_category(name, self._type)
            self.refresh()
            return True
        except Exception as e:
            print(f"Erreur lors de l'ajout de la catégorie : {e}")
            return False

    @pyqtSlot(int)
    def delete(self, category_id):
        """Supprime une catégorie par son ID."""
        from ..categories import delete_category
        try:
            delete_category(category_id)
            self.refresh()
            return True
        except Exception as e:
            print(f"Erreur lors de la suppression de la catégorie : {e}")
            return False

