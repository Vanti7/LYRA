import QtQuick 2.15
import QtQuick.Controls 6.5
import QtQuick.Layouts 1.15
import QtQuick.Window 2.15
import "components"

ApplicationWindow {
    visible: true
    width: 1000
    height: 700

    property int currentTab: 0

    ColumnLayout {
        anchors.fill: parent

        TabBar {
            id: tabBar
            Layout.fillWidth: true
            currentIndex: currentTab
            onCurrentIndexChanged: currentTab = currentIndex

            TabButton { text: "Tableau de bord" }
            TabButton { text: "Catégories" }
        }

        StackLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            currentIndex: currentTab

            // Tableau de bord
            Item {
                ColumnLayout {
                    anchors.fill: parent

                    Label {
                        id: incomeSummary
                        text: "Total revenus : 0.00 €"
                        color: "#FFFFFF"
                        font.pixelSize: 16
                        Layout.alignment: Qt.AlignHCenter
                    }
                    Label {
                        id: expenseSummary
                        text: "Total dépenses : 0.00 €"
                        color: "#FFFFFF"
                        font.pixelSize: 16
                        Layout.alignment: Qt.AlignHCenter
                    }
                    Label {
                        id: balanceLabel
                        text: "Solde restant : 0.00 €"
                        font.pixelSize: 22
                        font.bold: true
                        color: "#FFFFFF"
                        Layout.alignment: Qt.AlignHCenter
                    }

                    // Formulaire d'ajout des revenus
                    IncomeForm {
                        Layout.fillWidth: true
                    }

                    // Formulaire d'ajout des dépenses
                    ExpenseForm {
                        Layout.fillWidth: true
                    }

                    // Bouton de réinitialisation
                    Button {
                        id: resetButton
                        text: "Réinitialiser tout"
                        font.bold: true
                        palette.buttonText: "#FFF"
                        background: Rectangle { color: "#555"; radius: 4 }
                        onClicked: {
                            confirmDialog.dialogTitle = "Tout supprimer ?"
                            confirmDialog.dialogAccepted = function() { budgetManager.reset_data() }
                            confirmDialog.open()
                        }
                    }
                }
            }
            // Catégories
            Item {
                RowLayout {
                    anchors.fill: parent
                    spacing: 32

                    // Catégories Dépenses
                    CategoryManager {
                        model: CategoryExpense_model
                        title: "Catégories Dépenses"
                    }

                    // Catégories Revenus
                    CategoryManager {
                        model: CategoryIncome_model
                        title: "Catégories Revenus"
                    }
                }
            }
        }
    }

    // Dialog de confirmation réutilisable
    Dialogs {
        id: confirmDialog
        property string dialogTitle: ""
        property var dialogAccepted: function() {}
        title: dialogTitle
        onAccepted: {
            // code ici
        }
    }
}