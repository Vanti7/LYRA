import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import QtQuick.Window 2.15

ApplicationWindow {
    visible: true
    width: 1000
    height: 700
    title: "Lyra - Gestion de budget"

<<<<<<< HEAD
    property string selectedCategory: ""
    property var selectedIncome: null
    property var selectedExpense: null
=======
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
>>>>>>> 69ee974f09efecdc7c4c30b8fae066c9a7207546

    ColumnLayout {
        anchors.fill: parent
        spacing: 20
        anchors.margins: 10

<<<<<<< HEAD
        // Affiche un message si budgetManager n'est pas disponible
        Item {
            visible: !budgetManager
            Layout.fillWidth: true
            Layout.preferredHeight: 40

            Label {
                text: "Erreur : budgetManager n'est pas disponible. Vérifiez l'exposition côté Python."
                color: "red"
                font.bold: true
                anchors.centerIn: parent
            }
        }

        // Liste des revenus
        GroupBox {
            title: "Revenus"
            Layout.fillWidth: true
            Layout.preferredHeight: (parent.height - 100) * 0.45 // Responsive: 45% de la hauteur dispo

            ListView {
                id: incomeListView
                anchors.fill: parent
                model: budgetManager ? budgetManager.incomes : []

                delegate: ItemDelegate {
                    width: parent.width
                    property var income: modelData

                    RowLayout {
                        anchors.fill: parent
                        spacing: 10

                        Text {
                            text: income.amount.toLocaleString(Qt.locale(), 'f', 2) + " € - " + income.category + " (" + income.updated_at + ")"
                            verticalAlignment: Text.AlignVCenter
                            Layout.fillWidth: true
                        }

                        Button {
                            text: "Supprimer"
                            onClicked: {
                                var dlg = confirmDialog.createObject(parent);
                                dlg.openDialog("Supprimer ce revenu ?", function() {
                                    budgetManager.delete_income(income.id);
                                });
                            }
=======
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
>>>>>>> 69ee974f09efecdc7c4c30b8fae066c9a7207546
                        }
                    }

                    onClicked: {
                        selectedIncome = income;
                        selectedCategory = income.category;
                    }
                }
            }
        }

        // Formulaire d'ajout des revenus
        RowLayout {
            spacing: 10
            Layout.margins: 10
            Layout.fillWidth: true // Ajouté

            TextField {
                id: amountField
                placeholderText: "Montant"
                inputMethodHints: Qt.ImhFormattedNumbersOnly
                Layout.preferredWidth: 150
                Layout.fillWidth: true // Ajouté
            }

            ComboBox {
                id: categoryField
                model: ["Salaire", "Investissement", "Autre"]
                Layout.preferredWidth: 200
                Layout.fillWidth: true // Ajouté
            }

            Button {
                text: "Ajouter revenu"
                enabled: amountField.text !== "" && categoryField.currentIndex >= 0
                onClicked: {
                    var amount = parseFloat(amountField.text);
                    if (!isNaN(amount)) {
                        budgetManager.add_income(categoryField.currentText, amount);
                        amountField.text = "";
                        categoryField.currentIndex = -1;
                    }
                }
            }
        }

        // Liste des dépenses
        GroupBox {
            title: "Dépenses"
            Layout.fillWidth: true
            Layout.preferredHeight: (parent.height - 100) * 0.45 // Responsive: 45% de la hauteur dispo

            ListView {
                id: expenseListView
                anchors.fill: parent
                model: budgetManager ? budgetManager.expenses : []

                delegate: ItemDelegate {
                    width: parent.width
                    property var expense: modelData

                    RowLayout {
                        anchors.fill: parent
                        spacing: 10

                        Text {
                            text: (expense.amount !== undefined ? expense.amount.toLocaleString(Qt.locale(), 'f', 2) : "0.00")
                                + " € - "
                                + (expense.category !== undefined ? expense.category : "")
                                + " (" + (expense.updated_at !== undefined ? expense.updated_at : "") + ")"
                            verticalAlignment: Text.AlignVCenter
                            Layout.fillWidth: true
                        }

                        Button {
                            text: "Supprimer"
                            onClicked: {
                                var dlg = confirmDialog.createObject(parent);
                                dlg.openDialog("Supprimer cette dépense ?", function() {
                                    budgetManager.delete_expense(expense.id);
                                });
                            }
                        }
                    }

                    onClicked: {
                        selectedExpense = expense;
                        selectedCategory = expense.category;
                    }
                }
            }
        }

        // Formulaire d'ajout des dépenses (toujours visible en bas)
        Item {
            Layout.fillWidth: true
            Layout.preferredHeight: 60 // Responsive: hauteur fixe raisonnable

            RowLayout {
                anchors.fill: parent
                spacing: 10
                Layout.margins: 10
                Layout.fillWidth: true

                TextField {
                    id: expenseAmountField
                    placeholderText: "Montant dépense"
                    inputMethodHints: Qt.ImhFormattedNumbersOnly
                    Layout.preferredWidth: 150
                    Layout.fillWidth: true
                }

                ComboBox {
                    id: expenseCategoryField
                    model: ["Nourriture", "Transport", "Loisirs", "Autre"]
                    Layout.preferredWidth: 200
                    Layout.fillWidth: true
                }

                Button {
                    text: "Ajouter dépense"
                    enabled: expenseAmountField.text !== "" && expenseCategoryField.currentIndex >= 0
                    onClicked: {
                        var amount = parseFloat(expenseAmountField.text);
                        if (!isNaN(amount)) {
                            budgetManager.add_expense(expenseCategoryField.currentText, amount);
                            expenseAmountField.text = "";
                            expenseCategoryField.currentIndex = -1;
                        }
                    }
                }
            }
        }
<<<<<<< HEAD
    }

    // Boîte de dialogue de confirmation
    Component {
        id: confirmDialog

        Dialog {
            id: dialog
            property var onConfirmAction: null
            property string message: "" // Toujours initialisé
            title: "Confirmation"
            standardButtons: Dialog.Yes | Dialog.No
            modal: true

            contentItem: ColumnLayout {
                Label {
                    text: dialog.message || ""
                    wrapMode: Text.WordWrap
                }
            }

            onAccepted: {
                if (onConfirmAction) onConfirmAction();
=======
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
>>>>>>> 69ee974f09efecdc7c4c30b8fae066c9a7207546
            }

<<<<<<< HEAD
            function openDialog(message, onConfirm) { // Renommé ici
                dialog.message = message || "";
                dialog.onConfirmAction = onConfirm;
                dialog.open();
            }
=======
        Rectangle { width: parent.width; height: 2; color: "#555" }
        Label {
            id: balanceLabel
            text: "Solde restant : 0.00 €"
            font.pixelSize: 22
            font.bold: true
            color: "#FFFFFF"
            horizontalAlignment: Text.AlignHCenter
            Layout.alignment: Qt.AlignHCenter
>>>>>>> 69ee974f09efecdc7c4c30b8fae066c9a7207546
        }
    }
}
