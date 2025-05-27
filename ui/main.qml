import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window
import QtCharts
import "components"

ApplicationWindow {
    id: root
    visible: true
    width: 1400
    height: 800
    title: "Lyra - Gestion de budget"

    // Propriétés pour éviter les accès non qualifiés
    readonly property var manager: applicationData.budgetManager
    readonly property var provider: applicationData.chartProvider

    RowLayout {
        anchors.fill: parent
        spacing: 0

        // Zone des graphiques (gauche)
        Item {
            id: chartsArea
            Layout.fillHeight: true
            Layout.preferredWidth: parent.width * 0.6
            
            Rectangle {
                anchors.fill: parent
                color: "#1E1E1E"

                BudgetCharts {
                    anchors.fill: parent
                    anchors.margins: 16
                    chartData: root.provider
                }
            }
        }

        // Séparateur vertical
        Rectangle {
            Layout.fillHeight: true
            implicitWidth: 1
            color: "#333333"
        }

        // Zone de contrôle (droite)
        Item {
            id: controlArea
            Layout.fillHeight: true
            Layout.fillWidth: true

            Rectangle {
                anchors.fill: parent
                color: "#1E1E1E"

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 0
                    spacing: 0

                    // En-tête avec le résumé
                    Pane {
                        Layout.fillWidth: true
                        Layout.margins: 16
                        padding: 16
                        background: Rectangle {
                            color: "#2C2C2C"
                            radius: 4
                        }

                        GridLayout {
                            Layout.fillWidth: true
                            columns: 2
                            rowSpacing: 8
                            columnSpacing: 16

                            Label {
                                text: qsTr("Total revenus :")
                                color: "#FFFFFF"
                            }
                            Label {
                                id: incomeSummary
                                text: root.manager.get_total_income().toFixed(2) + " €"
                                color: "#4CAF50"
                                font.bold: true
                            }

                            Label {
                                text: qsTr("Total dépenses :")
                                color: "#FFFFFF"
                            }
                            Label {
                                id: expenseSummary
                                text: root.manager.get_total_expenses().toFixed(2) + " €"
                                color: "#F44336"
                                font.bold: true
                            }

                            Label {
                                text: qsTr("Solde :")
                                color: "#FFFFFF"
                            }
                            Label {
                                id: balanceLabel
                                text: root.manager.get_balance().toFixed(2) + " €"
                                color: root.manager.get_balance() >= 0 ? "#4CAF50" : "#F44336"
                                font.bold: true
                                font.pixelSize: 16
                            }
                        }
                    }

                    // Onglets
                    TabBar {
                        id: rightTabBar
                        Layout.fillWidth: true
                        Layout.leftMargin: 16
                        Layout.rightMargin: 16
                        
                        TabButton { 
                            text: qsTr("Saisie")
                            width: implicitWidth
                        }
                        TabButton { 
                            text: qsTr("Détails")
                            width: implicitWidth
                        }
                        TabButton { 
                            text: qsTr("Catégories")
                            width: implicitWidth
                        }
                    }

                    // Contenu des onglets
                    StackLayout {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Layout.margins: 16
                        currentIndex: rightTabBar.currentIndex

                        // Onglet Saisie
                        Item {
                            ScrollView {
                                anchors.fill: parent
                                clip: true

                                ColumnLayout {
                                    Layout.fillWidth: true
                                    Layout.fillHeight: true
                                    spacing: 16

                                    // Formulaire des revenus
                                    GroupBox {
                                        Layout.fillWidth: true
                                        title: qsTr("Nouveau revenu")
                                        background: Rectangle {
                                            color: "#2C2C2C"
                                            radius: 4
                                        }
                                        IncomeForm {
                                            Layout.fillWidth: true
                                        }
                                    }

                                    // Formulaire des dépenses
                                    GroupBox {
                                        Layout.fillWidth: true
                                        title: qsTr("Nouvelle dépense")
                                        background: Rectangle {
                                            color: "#2C2C2C"
                                            radius: 4
                                        }
                                        ExpenseForm {
                                            Layout.fillWidth: true
                                        }
                                    }
                                }
                            }
                        }

                        // Onglet Détails
                        TransactionDetails {}

                        // Onglet Catégories
                        CategoryManager {}
                    }
                }
            }
        }
    }

    // Dialogs de confirmation
    Dialogs {
        id: confirmDialog
        onConfirm: root.manager.reset_data()
    }

    // Connexion aux changements de données
    Connections {
        target: root.manager
        
        function onDataChanged() {
            incomeSummary.text = root.manager.get_total_income().toFixed(2) + " €"
            expenseSummary.text = root.manager.get_total_expenses().toFixed(2) + " €"
            balanceLabel.text = root.manager.get_balance().toFixed(2) + " €"
            balanceLabel.color = root.manager.get_balance() >= 0 ? "#4CAF50" : "#F44336"
        }
    }
}