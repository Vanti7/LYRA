import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import QtQuick.Window 2.15

ApplicationWindow {
    visible: true
    width: 1000
    height: 700
    title: "Lyra - Gestion de budget"

    property string selectedCategory: ""
    property var selectedIncome: null
    property var selectedExpense: null

    ColumnLayout {
        anchors.fill: parent
        spacing: 20
        anchors.margins: 10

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
            }

            function openDialog(message, onConfirm) { // Renommé ici
                dialog.message = message || "";
                dialog.onConfirmAction = onConfirm;
                dialog.open();
            }
        }
    }
}
