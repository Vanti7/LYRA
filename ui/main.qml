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

    // Confirmation dialog using Controls.Dialog
    Dialog {
        id: confirmDialog
        title: dialogTitle
        modal: true
        standardButtons: Dialog.Yes | Dialog.No
        onAccepted: dialogAccepted()
    }

    // Dialog properties
    property string dialogTitle: ""
    property var dialogAccepted: function() {}

    // Refresh data function
    function refreshData() {
        incomeModel.clear()
        expenseModel.clear()
        for (var i = 0; i < budgetManager.get_incomes().length; i++) {
            var item = budgetManager.get_incomes()[i]
            incomeModel.append({ label: item.label, amount: item.amount })
        }
        for (var i = 0; i < budgetManager.get_expenses().length; i++) {
            var item = budgetManager.get_expenses()[i]
            expenseModel.append({ label: item.label, amount: item.amount })
        }
        incomeSummary.text = "Total revenus : " + budgetManager.get_total_income().toFixed(2) + " €"
        expenseSummary.text = "Total dépenses : " + budgetManager.get_total_expenses().toFixed(2) + " €"
        balanceLabel.text = "Solde restant : " + budgetManager.get_balance().toFixed(2) + " €"
    }

    Component.onCompleted: {
        budgetManager.dataChanged.connect(refreshData)
        refreshData()
        if (incomeModel.count === 0) {
            budgetManager.add_income("Salaire", 0)
        }
        if (expenseModel.count === 0) {
            budgetManager.add_expense("Loyer", 0)
        }
    }

    // Keyboard shortcuts
    Shortcut {
        sequence: "Ctrl+N"
        onActivated: budgetManager.add_income("", 0)
    }
    Shortcut {
        sequence: "Ctrl+Shift+N"
        onActivated: budgetManager.add_expense("", 0)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 16

        // Revenus section
        Label {
            text: "Revenus"
            font.pixelSize: 18
            color: "#CCCCCC"
        }
        ScrollView {
            Layout.preferredHeight: Math.min(incomeModel.count * 50, 250)
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 8
                Repeater {
                    model: incomeModel
                    delegate: RowLayout {
                        spacing: 8
                        opacity: 1
                        Behavior on opacity {
                            NumberAnimation { duration: 200 }
                        }
                        Rectangle {
                            width: parent.width
                            height: 1
                            color: "#444"
                        }
                        TextField {
                            id: incomeLabelField
                            text: model.label
                            placeholderText: "Description"
                            background: Rectangle { color: "#3A3A3A"; radius: 4 }
                            color: "#FFFFFF"
                            placeholderTextColor: "#777"
                            Layout.preferredWidth: 300
                            onEditingFinished: {
                                budgetManager.update_income(index, incomeLabelField.text,
                                    parseFloat(incomeAmountField.text) || 0)
                            }
                        }
                        TextField {
                            id: incomeAmountField
                            text: model.amount.toString()
                            validator: DoubleValidator { bottom: 0 }
                            placeholderText: "Montant"
                            background: Rectangle { color: "#3A3A3A"; radius: 4 }
                            color: "#FFFFFF"
                            placeholderTextColor: "#777"
                            inputMethodHints: Qt.ImhFormattedNumbersOnly
                            Layout.preferredWidth: 100
                            onEditingFinished: {
                                budgetManager.update_income(index, incomeLabelField.text,
                                    parseFloat(incomeAmountField.text) || 0)
                            }
                        }
                        Button {
                            text: "🗑"
                            background: Rectangle { color: "transparent" }
                            onClicked: {
                                dialogTitle = "Supprimer ce revenu ?"
                                dialogAccepted = function() { budgetManager.delete_income(index) }
                                confirmDialog.open()
                            }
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
            contentItem: Text { text: addIncomeButton.text; color: "#FFF" }
            onClicked: budgetManager.add_income("", 0)
        }

        // Dépenses
        Label {
            text: "Dépenses"
            font.pixelSize: 18
            color: "#CCCCCC"
        }
        ScrollView {
            Layout.preferredHeight: Math.min(expenseModel.count * 50, 250)
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 8
                Repeater {
                    model: expenseModel
                    delegate: RowLayout {
                        spacing: 8
                        opacity: 1
                        Behavior on opacity {
                            NumberAnimation { duration: 200 }
                        }
                        Rectangle {
                            width: parent.width
                            height: 1
                            color: "#444"
                        }
                        TextField {
                            id: expenseLabelField
                            text: model.label
                            placeholderText: "Description"
                            background: Rectangle { color: "#3A3A3A"; radius: 4 }
                            color: "#FFFFFF"
                            placeholderTextColor: "#777"
                            Layout.preferredWidth: 300
                            onEditingFinished: {
                                budgetManager.update_expense(index,
                                    expenseLabelField.text,
                                    parseFloat(expenseAmountField.text) || 0)
                            }
                        }
                        TextField {
                            id: expenseAmountField
                            text: model.amount.toString()
                            validator: DoubleValidator { bottom: 0 }
                            placeholderText: "Montant"
                            background: Rectangle { color: "#3A3A3A"; radius: 4 }
                            color: "#FFFFFF"
                            placeholderTextColor: "#777"
                            inputMethodHints: Qt.ImhFormattedNumbersOnly
                            Layout.preferredWidth: 100
                            onEditingFinished: {
                                budgetManager.update_expense(index,
                                    expenseLabelField.text,
                                    parseFloat(expenseAmountField.text) || 0)
                            }
                        }
                        Button {
                            text: "🗑"
                            background: Rectangle { color: "transparent" }
                            onClicked: {
                                dialogTitle = "Supprimer cette dépense ?"
                                dialogAccepted = function() { budgetManager.delete_expense(index) }
                                confirmDialog.open()
                            }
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
            contentItem: Text { text: addExpenseButton.text; color: "#FFF" }
            onClicked: budgetManager.add_expense("", 0)
        }

        Button {
            id: resetButton
            text: "Réinitialiser tout"
            font.bold: true
            palette.buttonText: "#FFF"
            background: Rectangle { color: "#555"; radius: 4 }
            contentItem: Text { text: resetButton.text; color: "#FFF" }
            onClicked: {
                dialogTitle = "Tout supprimer ?"
                dialogAccepted = function() { budgetManager.reset_data() }
                confirmDialog.open()
            }
        }

        Rectangle {
            width: parent.width
            height: 2
            color: "#555"
        }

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
