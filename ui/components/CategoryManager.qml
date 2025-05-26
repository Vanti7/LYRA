import QtQuick 2.15
import QtQuick.Controls 6.5

Column {
    id: categoryManagerRoot
    property var model
    property string title: "Gestion des catégories"
    property var categoryExpense_model
    property var categoryIncome_model
    property var budgetManager

    spacing: 16
    width: parent ? parent.width : 400

    Text {
        text: categoryManagerRoot.title
        font.bold: true
        font.pixelSize: 18
    }

    ListView {
        id: categoryList
        width: parent.width
        height: 300
        model: model
        delegate: Text {
            required property var modelData
            property string categoryName: modelData.name
            property string categoryType: modelData.type
            text: categoryName + " (" + categoryType + ")"
            Component.onCompleted: {
                console.log("name:", categoryName, "type:", categoryType)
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
                categoryManagerRoot.budgetManager.add_category(newCategoryName.text, newCategoryType.currentText)
                categoryManagerRoot.budgetManager.add_category(newCategoryName.text, newCategoryType.currentText)
                newCategoryName.text = ""
                if (typeof categoryManagerRoot.CategoryExpense_model !== "undefined") {
                    categoryManagerRoot.CategoryExpense_model.refresh()
                }
                if (typeof categoryManagerRoot.CategoryIncome_model !== "undefined") {
                    categoryManagerRoot.CategoryIncome_model.refresh()
                }
            }
        }
    }
}