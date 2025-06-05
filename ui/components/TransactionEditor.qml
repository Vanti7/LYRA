import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import QtQuick.Controls.Material 2.15

Dialog {
    id: transactionEditorDialog
    title: qsTr("Modifier la transaction")
    modal: true
    standardButtons: Dialog.Save | Dialog.Cancel

    property var transaction: null
    property var categoryModel: null
    property var subcategoryModel: null
    property var transactionModel: null

    function open(trans) {
        transaction = trans
        labelField.text = trans.label
        amountField.text = trans.amount
        dateField.text = trans.date
        
        // Trouver l'index de la catégorie
        for (let i = 0; i < categoryCombo.model.rowCount(); i++) {
            let idx = categoryCombo.model.index(i, 0)
            if (categoryCombo.model.data(idx, categoryCombo.model.NAME_ROLE) === trans.category) {
                categoryCombo.currentIndex = i
                break
            }
        }
        
        // Mettre à jour le modèle des sous-catégories
        if (subcategoryModel) {
            subcategoryModel.parent_category_id = categoryCombo.model.data(
                categoryCombo.model.index(categoryCombo.currentIndex, 0),
                categoryCombo.model.ID_ROLE
            )
        }
        
        visible = true
    }

    contentItem: ColumnLayout {
        spacing: 16

        GridLayout {
            columns: 2
            rowSpacing: 8
            columnSpacing: 16

            Label {
                text: qsTr("Date")
                color: "#FFFFFF"
            }
            TextField {
                id: dateField
                Layout.fillWidth: true
                placeholderText: qsTr("YYYY-MM-DD")
                color: "#FFFFFF"
                background: Rectangle {
                    color: "#1C1C1C"
                    border.color: "#3C3C3C"
                    radius: 4
                }
            }

            Label {
                text: qsTr("Libellé")
                color: "#FFFFFF"
            }
            TextField {
                id: labelField
                Layout.fillWidth: true
                placeholderText: qsTr("Description")
                color: "#FFFFFF"
                background: Rectangle {
                    color: "#1C1C1C"
                    border.color: "#3C3C3C"
                    radius: 4
                }
            }

            Label {
                text: qsTr("Montant")
                color: "#FFFFFF"
            }
            TextField {
                id: amountField
                Layout.fillWidth: true
                placeholderText: qsTr("0.00")
                color: "#FFFFFF"
                validator: DoubleValidator {
                    bottom: 0.0
                    decimals: 2
                    notation: DoubleValidator.StandardNotation
                }
                background: Rectangle {
                    color: "#1C1C1C"
                    border.color: "#3C3C3C"
                    radius: 4
                }
            }

            Label {
                text: qsTr("Catégorie")
                color: "#FFFFFF"
            }
            ComboBox {
                id: categoryCombo
                Layout.fillWidth: true
                model: categoryModel
                textRole: "name"
                onCurrentIndexChanged: {
                    if (subcategoryModel) {
                        subcategoryModel.parent_category_id = model.data(
                            model.index(currentIndex, 0),
                            model.ID_ROLE
                        )
                    }
                }
            }

            Label {
                text: qsTr("Sous-catégorie")
                color: "#FFFFFF"
            }
            ComboBox {
                id: subcategoryCombo
                Layout.fillWidth: true
                model: subcategoryModel
                textRole: "name"
                enabled: model && model.rowCount() > 0
            }
        }
    }

    onAccepted: {
        if (transaction && transactionModel) {
            let subcategory = subcategoryCombo.enabled && subcategoryCombo.currentIndex >= 0
                ? subcategoryCombo.model.data(
                    subcategoryCombo.model.index(subcategoryCombo.currentIndex, 0),
                    subcategoryCombo.model.NAME_ROLE
                )
                : null

            transactionModel.update(
                transaction.id,
                labelField.text,
                parseFloat(amountField.text),
                categoryCombo.model.data(
                    categoryCombo.model.index(categoryCombo.currentIndex, 0),
                    categoryCombo.model.NAME_ROLE
                ),
                subcategory
            )

            if (dateField.text !== transaction.date) {
                transactionModel.update_date(transaction.id, dateField.text)
            }
        }
    }
} 