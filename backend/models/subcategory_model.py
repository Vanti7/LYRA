from PyQt6.QtCore import QAbstractListModel, Qt, QModelIndex, QVariant, pyqtSlot, pyqtSignal, pyqtProperty
from ..categories import get_subcategories, add_subcategory, delete_subcategory, update_subcategory

class SubcategoryModel(QAbstractListModel):
    """
    Modèle Qt pour exposer les sous-catégories à QML.
    """
    ID_ROLE = Qt.ItemDataRole.UserRole + 1
    NAME_ROLE = Qt.ItemDataRole.UserRole + 2
    PARENT_ID_ROLE = Qt.ItemDataRole.UserRole + 3
    PARENT_NAME_ROLE = Qt.ItemDataRole.UserRole + 4
    PARENT_TYPE_ROLE = Qt.ItemDataRole.UserRole + 5

    dataChanged = pyqtSignal()
    parentCategoryIdChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent_category_id = None
        self._subcategories = []

    @pyqtProperty(int, notify=parentCategoryIdChanged)
    def parent_category_id(self):
        return self._parent_category_id

    @parent_category_id.setter
    def parent_category_id(self, value):
        if self._parent_category_id != value:
            self._parent_category_id = value
            self._subcategories = self._fetch_subcategories()
            self.parentCategoryIdChanged.emit()
            self.dataChanged.emit()

    def _fetch_subcategories(self):
        """Récupère les sous-catégories depuis la base de données."""
        if self._parent_category_id is None:
            return []
        subcats = get_subcategories(self._parent_category_id)
        return [dict(row) for row in subcats]

    def rowCount(self, parent=QModelIndex()):
        return len(self._subcategories)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return QVariant()
        
        subcategory = self._subcategories[index.row()]
        
        if role == self.ID_ROLE:
            return subcategory["id"]
        if role == self.NAME_ROLE or role == Qt.ItemDataRole.DisplayRole:
            return subcategory["name"]
        if role == self.PARENT_ID_ROLE:
            return subcategory["parent_category_id"]
        if role == self.PARENT_NAME_ROLE:
            return subcategory["parent_name"]
        if role == self.PARENT_TYPE_ROLE:
            return subcategory["parent_type"]
        
        return QVariant()

    def roleNames(self):
        return {
            self.ID_ROLE: b"id",
            self.NAME_ROLE: b"name",
            self.PARENT_ID_ROLE: b"parentId",
            self.PARENT_NAME_ROLE: b"parentName",
            self.PARENT_TYPE_ROLE: b"parentType",
        }

    @pyqtSlot()
    def refresh(self):
        """Rafraîchit la liste des sous-catégories depuis la base."""
        self.beginResetModel()
        self._subcategories = self._fetch_subcategories()
        self.endResetModel()
        self.dataChanged.emit()

    @pyqtSlot(str)
    def add(self, name):
        """Ajoute une nouvelle sous-catégorie."""
        if self._parent_category_id is None:
            return False
        
        success = add_subcategory(name, self._parent_category_id)
        if success:
            self.refresh()
        return success

    @pyqtSlot(int)
    def delete(self, subcategory_id):
        """Supprime une sous-catégorie par son ID."""
        try:
            delete_subcategory(subcategory_id)
            self.refresh()
            return True
        except Exception as e:
            print(f"Erreur lors de la suppression de la sous-catégorie : {e}")
            return False

    @pyqtSlot(int, str)
    def update(self, subcategory_id, new_name):
        """Met à jour le nom d'une sous-catégorie."""
        try:
            update_subcategory(subcategory_id, new_name)
            self.refresh()
            return True
        except Exception as e:
            print(f"Erreur lors de la mise à jour de la sous-catégorie : {e}")
            return False

    @pyqtSlot(int, str, int)
    def update_with_parent(self, subcategory_id, new_name, new_parent_id):
        """Met à jour le nom et la catégorie parente d'une sous-catégorie."""
        try:
            update_subcategory(subcategory_id, new_name, new_parent_id)
            self.refresh()
            return True
        except Exception as e:
            print(f"Erreur lors de la mise à jour de la sous-catégorie : {e}")
            return False 