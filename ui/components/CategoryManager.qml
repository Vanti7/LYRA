import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import App 1.0
import "." as Components

Item {
    id: categoryManagerRoot
    Layout.fillWidth: true
    Layout.fillHeight: true

    required property var incomeModel
    required property var expenseModel

    ColumnLayout {
        anchors.fill: parent
        spacing: 16

        // En-tête
        Label {
            text: qsTr("Gestion des catégories")
            font.pixelSize: 18
            font.bold: true
            color: "#FFFFFF"
            Layout.fillWidth: true
        }

        // Conteneur des listes
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 16

            // Liste des catégories de dépenses
            GroupBox {
                title: qsTr("Catégories de dépenses")
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.minimumWidth: 200

                background: Rectangle {
                    color: "#2C2C2C"
                    border.color: "#3C3C3C"
                    radius: 4
                }

                ListView {
                    id: expenseList
                    anchors.fill: parent
                    anchors.margins: 8
                    model: expenseModel
                    clip: true
                    spacing: 4

                    delegate: CategoryDelegate {
                        required property var modelData
                        width: expenseList.width
                        category: modelData
                        categoryName: modelData.name
                        categoryId: modelData.id
                        onRemoveClicked: expenseModel.delete(categoryId)
                        
                        // Sous-catégories
                        ListView {
                            id: subcategoriesList
                            width: parent.width - 20
                            height: contentHeight
                            anchors.left: parent.left
                            anchors.leftMargin: 20
                            model: SubcategoryModel {
                                parent_category_id: categoryId
                            }
                            delegate: SubcategoryDelegate {
                                required property var modelData
                                width: subcategoriesList.width
                                subcategoryName: modelData.name
                                subcategoryId: modelData.id
                                onRemoveClicked: subcategoryModel.delete(subcategoryId)
                            }
                            spacing: 2
                        }
                        
                        // Bouton d'ajout de sous-catégorie
                        Button {
                            text: "+"
                            width: 24
                            height: 24
                            anchors.right: parent.right
                            anchors.rightMargin: 40
                            onClicked: addSubcategoryDialog.open(categoryId)
                        }
                    }
                }
            }

            // Liste des catégories de revenus
            GroupBox {
                title: qsTr("Catégories de revenus")
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.minimumWidth: 200

                background: Rectangle {
                    color: "#2C2C2C"
                    border.color: "#3C3C3C"
                    radius: 4
                }

                ListView {
                    id: incomeList
                    anchors.fill: parent
                    anchors.margins: 8
                    model: incomeModel
                    clip: true
                    spacing: 4

                    delegate: CategoryDelegate {
                        required property var modelData
                        width: incomeList.width
                        category: modelData
                        categoryName: modelData.name
                        categoryId: modelData.id
                        onRemoveClicked: incomeModel.delete(categoryId)
                        
                        // Sous-catégories
                        ListView {
                            id: incomeSubcategoriesList
                            width: parent.width - 20
                            height: contentHeight
                            anchors.left: parent.left
                            anchors.leftMargin: 20
                            model: SubcategoryModel {
                                parent_category_id: categoryId
                            }
                            delegate: SubcategoryDelegate {
                                required property var modelData
                                width: incomeSubcategoriesList.width
                                subcategoryName: modelData.name
                                subcategoryId: modelData.id
                                onRemoveClicked: incomeSubcategoryModel.delete(subcategoryId)
                            }
                            spacing: 2
                        }
                        
                        // Bouton d'ajout de sous-catégorie
                        Button {
                            text: "+"
                            width: 24
                            height: 24
                            anchors.right: parent.right
                            anchors.rightMargin: 40
                            onClicked: addSubcategoryDialog.open(categoryId)
                        }
                    }
                }
            }
        }

        // Formulaire d'ajout de catégorie
        GroupBox {
            title: qsTr("Ajouter une catégorie")
            Layout.fillWidth: true
            Layout.minimumHeight: 100

            background: Rectangle {
                color: "#2C2C2C"
                border.color: "#3C3C3C"
                radius: 4
            }

            RowLayout {
                anchors.fill: parent
                anchors.margins: 8
                spacing: 8

                TextField {
                    id: categoryNameField
                    Layout.fillWidth: true
                    placeholderText: qsTr("Nom de la catégorie")
                    color: "#FFFFFF"
                    background: Rectangle {
                        color: "#1C1C1C"
                        border.color: "#3C3C3C"
                        radius: 4
                    }
                }

                ComboBox {
                    id: categoryTypeCombo
                    Layout.preferredWidth: 150
                    model: [qsTr("Dépense"), qsTr("Revenu")]
                    currentIndex: 0
                }

                Button {
                    text: qsTr("Ajouter")
                    enabled: categoryNameField.text.length > 0
                    onClicked: {
                        if (categoryTypeCombo.currentIndex === 0) {
                            expenseModel.add(categoryNameField.text)
                        } else {
                            incomeModel.add(categoryNameField.text)
                        }
                        categoryNameField.text = ""
                    }
                }
            }
        }
    }

    // Dialogue d'ajout de sous-catégorie
    Dialog {
        id: addSubcategoryDialog
        title: qsTr("Ajouter une sous-catégorie")
        modal: true
        standardButtons: Dialog.Ok | Dialog.Cancel

        property int parentCategoryId: -1

        function open(categoryId) {
            parentCategoryId = categoryId
            visible = true
            subcategoryNameField.text = ""
            subcategoryNameField.forceActiveFocus()
        }

        contentItem: ColumnLayout {
            spacing: 8

            TextField {
                id: subcategoryNameField
                Layout.fillWidth: true
                placeholderText: qsTr("Nom de la sous-catégorie")
                color: "#FFFFFF"
                background: Rectangle {
                    color: "#1C1C1C"
                    border.color: "#3C3C3C"
                    radius: 4
                }
            }
        }

        onAccepted: {
            if (subcategoryNameField.text.length > 0) {
                // La sous-catégorie sera ajoutée via le modèle approprié
                var model = expenseList.itemAtIndex(parentCategoryId)?.subcategoryModel
                           || incomeList.itemAtIndex(parentCategoryId)?.subcategoryModel
                if (model) {
                    model.add(subcategoryNameField.text)
                }
            }
        }
    }
}