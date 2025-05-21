import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

ApplicationWindow {
    visible: true
    width: 600
    height: 600
    title: "Lyra - Budget"
    color: "#2E2E2E"

    // Data models from backend
    ListModel {
        id: incomeModel
    }
    ListModel {
        id: expenseModel
    }

    // Summary labels
    Label {
        id: incomeSummary
        text: "Total revenus : 0.00 €"
        color: "#FFFFFF"
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.topMargin: 10
    }
    Label {
        id: expenseSummary
        text: "Total dépenses : 0.00 €"
        color: "#FFFFFF"
        anchors.top: incomeSummary.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.topMargin: 4
    }

    // Confirmation dialog
    Dialog {
        id: confirmDialog
        title: dialogTitle
        modal: true
        standardButtons: Dialog.Yes | Dialog.No
        onAccepted: dialogAccepted()
    }
    property string dialogTitle: ""
    property var dialogAccepted: function() {}

    // Refresh data: include id for deletion
    function refreshData() {
        incomeModel.clear()
        expenseModel.clear()
        var incomes = budgetManager.get_incomes()
        for (var i = 0; i < incomes.length; i++) {
            var item = incomes[i]
            incomeModel.append({ id: item.id, label: item.label, amount: item.amount, updated_at: item.updated_at })
        }
        var expenses = budgetManager.get_expenses()
        for (var i = 0; i < expenses.length; i++) {
            var item = expenses[i]
            expenseModel.append({ id: item.id, label: item.label, amount: item.amount, updated_at: item.updated_at })
        }
        incomeSummary.text = "Total revenus : " + budgetManager.get_total_income().toFixed(2) + " €"
        expenseSummary.text = "Total dépenses : " + budgetManager.get_total_expenses().toFixed(2) + " €"
        balanceLabel.text = "Solde restant : " + budgetManager.get_balance().toFixed(2) + " €"
    }

    Component.onCompleted: {
        if (budgetManager && budgetManager.dataChanged) {
            budgetManager.dataChanged.connect(refreshData)
        }
        refreshData()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 16

        Label {
            text: "Revenus"
            font.pixelSize: 18
            color: "#CCCCCC"
        }
        ScrollView {
            Layout.preferredHeight: Math.min(incomeModel.count * 65, 250)
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 4
                Repeater {
                    model: incomeModel
                    delegate: ColumnLayout {
                        spacing: 2
                        RowLayout {
                            spacing: 8
                            Behavior on opacity { NumberAnimation { duration: 200 } }
                            Rectangle { width: parent.width; height: 1; color: "#444" }
                            TextField {
                                id: incomeLabelField
                                text: label
                                placeholderText: "Description"
                                background: Rectangle { color: "#3A3A3A"; radius: 4 }
                                color: "#FFFFFF"
                                Layout.preferredWidth: 300
                                onEditingFinished: {
                                    budgetManager.update_income(id, incomeLabelField.text,
                                        parseFloat(incomeAmountField.text) || 0)
                                }
                            }
                            TextField {
                                id: incomeAmountField
                                text: amount.toString()
                                validator: DoubleValidator { bottom: 0 }
                                placeholderText: "Montant"
                                background: Rectangle { color: "#3A3A3A"; radius: 4 }
                                color: "#FFFFFF"
                                Layout.preferredWidth: 100
                                onEditingFinished: {
                                    budgetManager.update_income(id, incomeLabelField.text,
                                        parseFloat(incomeAmountField.text) || 0)
                                }
                            }
                            Button {
                                text: "🗑"
                                background: Rectangle { color: "transparent" }
                                onClicked: {
                                    dialogTitle = "Supprimer ce revenu ?"
                                    dialogAccepted = function() { budgetManager.delete_income(id) }
                                    confirmDialog.open()
                                }
                            }
                        }
                        Label {
                            text: "Mis à jour : " + updated_at
                            font.pixelSize: 10
                            color: "#999"
                            Layout.leftMargin: 12
                        }
                    }
                }
            }
        }
        Button {
            id: addIncomeButton
            text: "+ Ajouter un revenu"
            font.bold: true
            palette.buttonText: "#FFF"
            background: Rectangle { color: "#444"; radius: 6 }
            Layout.alignment: Qt.AlignLeft
            onClicked: budgetManager.add_income("", 0)
        }

        Label {
            text: "Dépenses"
            font.pixelSize: 18
            color: "#CCCCCC"
        }
        ScrollView {
            Layout.preferredHeight: Math.min(expenseModel.count * 65, 250)
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 4
                Repeater {
                    model: expenseModel
                    delegate: ColumnLayout {
                        spacing: 2
                        RowLayout {
                            spacing: 8
                            Behavior on opacity { NumberAnimation { duration: 200 } }
                            Rectangle { width: parent.width; height: 1; color: "#444" }
                            TextField {
                                id: expenseLabelField
                                text: label
                                placeholderText: "Description"
                                background: Rectangle { color: "#3A3A3A"; radius: 4 }
                                color: "#FFFFFF"
                                Layout.preferredWidth: 300
                                onEditingFinished: {
                                    budgetManager.update_expense(id, expenseLabelField.text,
                                        parseFloat(expenseAmountField.text) || 0)
                                }
                            }
                            TextField {
                                id: expenseAmountField
                                text: amount.toString()
                                validator: DoubleValidator { bottom: 0 }
                                placeholderText: "Montant"
                                background: Rectangle { color: "#3A3A3A"; radius: 4 }
                                color: "#FFFFFF"
                                Layout.preferredWidth: 100
                                onEditingFinished: {
                                    budgetManager.update_expense(id, expenseLabelField.text,
                                        parseFloat(expenseAmountField.text) || 0)
                                }
                            }
                            Button {
                                text: "🗑"
                                background: Rectangle { color: "transparent" }
                                onClicked: {
                                    dialogTitle = "Supprimer cette dépense ?"
                                    dialogAccepted = function() { budgetManager.delete_expense(id) }
                                    confirmDialog.open()
                                }
                            }
                        }
                        Label {
                            text: "Mis à jour : " + updated_at
                            font.pixelSize: 10
                            color: "#999"
                            Layout.leftMargin: 12
                        }
                    }
                }
            }
        }
        Button {
            id: addExpenseButton
            text: "+ Ajouter une dépense"
            font.bold: true
            palette.buttonText: "#FFF"
            background: Rectangle { color: "#444"; radius: 6 }
            Layout.alignment: Qt.AlignLeft
            onClicked: budgetManager.add_expense("", 0)
        }

        Button {
            id: resetButton
            text: "Réinitialiser tout"
            font.bold: true
            palette.buttonText: "#FFF"
            background: Rectangle { color: "#555"; radius: 4 }
            onClicked: {
                dialogTitle = "Tout supprimer ?"
                dialogAccepted = function() { budgetManager.reset_data() }
                confirmDialog.open()
            }
        }

        Rectangle { width: parent.width; height: 2; color: "#555" }
        Label {
            id: balanceLabel
            text: "Solde restant : 0.00 €"
            font.pixelSize: 22
            font.bold: true
            color: "#FFFFFF"
            horizontalAlignment: Text.AlignHCenter
            Layout.alignment: Qt.AlignHCenter
        }
    }
}
