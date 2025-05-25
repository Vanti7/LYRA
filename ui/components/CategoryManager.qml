import QtQuick 2.15
import QtQuick.Controls 2.15

Column {
    spacing: 16
    width: parent ? parent.width : 400

    Label {
        text: qsTr("Gestion des catégories")
        font.bold: true
        font.pixelSize: 18
    }

    ListView {
        id: categoryList
        width: parent.width
        height: 300
        model: CategoryExpense_model // ou CategoryIncome_model selon le contexte
        delegate: Row {
            spacing: 8
            TextField {
                id: nameField
                text: model.name
                width: 120
                onEditingFinished: {
                    if (nameField.text !== model.name) {
                        budgetManager.update_category(model.id, nameField.text, model.type)
                        CategoryExpense_model.refresh()
                    }
                }
            }
            ComboBox {
                id: typeCombo
                width: 100
                model: ["depense", "revenu"]
                currentIndex: model.type === "depense" ? 0 : 1
                onCurrentIndexChanged: {
                    if (typeCombo.currentText !== model.type) {
                        budgetManager.update_category(model.id, nameField.text, typeCombo.currentText)
                        CategoryExpense_model.refresh()
                    }
                }
            }
            Button {
                text: qsTr("Supprimer")
                onClicked: {
                    budgetManager.delete_category(model.id)
                    CategoryExpense_model.refresh()
                }
            }
        }
    }

    // Ajout d'une nouvelle catégorie
    Row {
        spacing: 8
        TextField {
            id: newCategoryName
            placeholderText: qsTr("Nouvelle catégorie")
            width: 120
        }
        ComboBox {
            id: newCategoryType
            width: 100
            model: ["depense", "revenu"]
        }
        Button {
            text: qsTr("Ajouter")
            enabled: newCategoryName.text.length > 0
            onClicked: {
                budgetManager.add_category(newCategoryName.text, newCategoryType.currentText)
                newCategoryName.text = ""
                CategoryExpense_model.refresh()
                CategoryIncome_model.refresh()
            }
        }
    }
}