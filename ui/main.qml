import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCharts
import "components"

ApplicationWindow {
    id: root
    visible: true
    width: 1400
    height: 800
    title: "Lyra - Gestion de budget"
    color: "#1E1E1E"  // Fond sombre uniforme

    // Propriétés pour accès rapide aux modèles
    property var budgetManager: applicationData.budgetManager
    property var chartProvider: applicationData.chartProvider

    // Layout principal : séparation gauche/droite
    SplitView {
        anchors.fill: parent
        orientation: Qt.Horizontal

        handle: Rectangle {
            implicitWidth: 2
            implicitHeight: parent.height
            color: SplitHandle.pressed ? "#666" : "#333"
        }

        // Zone des graphiques (gauche)
        Rectangle {
            SplitView.preferredWidth: root.width * 0.6
            SplitView.minimumWidth: 600
            color: "#1E1E1E"

            BudgetCharts {
                anchors.fill: parent
                anchors.margins: 16
                chartData: root.chartProvider
            }
        }

        // Zone de contrôle (droite)
        Rectangle {
            SplitView.fillWidth: true
            SplitView.minimumWidth: 400
            color: "#1E1E1E"

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 16

                // En-tête avec le résumé
                Pane {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 100
                    background: Rectangle {
                        color: "#2C2C2C"
                        radius: 4
                    }

                    ColumnLayout {
                        anchors.fill: parent
                        spacing: 8

                        Label {
                            text: qsTr("Résumé")
                            font.pixelSize: 18
                            font.bold: true
                            color: "#FFFFFF"
                        }

                        GridLayout {
                            columns: 2
                            rowSpacing: 8
                            columnSpacing: 16

                            Label {
                                text: qsTr("Total revenus:")
                                color: "#AAAAAA"
                            }
                            Label {
                                id: incomeSummary
                                text: root.budgetManager.get_total_income().toFixed(2) + " €"
                                color: "#4CAF50"
                                font.bold: true
                            }

                            Label {
                                text: qsTr("Total dépenses:")
                                color: "#AAAAAA"
                            }
                            Label {
                                id: expenseSummary
                                text: root.budgetManager.get_total_expenses().toFixed(2) + " €"
                                color: "#F44336"
                                font.bold: true
                            }

                            Label {
                                text: qsTr("Solde:")
                                color: "#FFFFFF"
                                font.bold: true
                            }
                            Label {
                                id: balanceLabel
                                text: root.budgetManager.get_balance().toFixed(2) + " €"
                                color: root.budgetManager.get_balance() >= 0 ? "#4CAF50" : "#F44336"
                                font.bold: true
                                font.pixelSize: 16
                            }
                        }
                    }
                }

                // Zone d'onglets
                TabBar {
                    id: rightTabBar
                    Layout.fillWidth: true
                    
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
                    currentIndex: rightTabBar.currentIndex

                    // Onglet Saisie
                    ScrollView {
                        clip: true
                        
                        ColumnLayout {
                            width: parent.width
                            spacing: 16

                            GroupBox {
                                title: qsTr("Nouveau revenu")
                                Layout.fillWidth: true
                                
                                IncomeForm {
                                    anchors.fill: parent
                                }
                            }

                            GroupBox {
                                title: qsTr("Nouvelle dépense")
                                Layout.fillWidth: true
                                
                                ExpenseForm {
                                    anchors.fill: parent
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

    // Dialogs de confirmation
    Dialogs {
        id: confirmDialog
        onConfirm: root.budgetManager.reset_data()
    }

    // Mise à jour des données
    Connections {
        target: root.budgetManager
        function onDataChanged() {
            incomeSummary.text = root.budgetManager.get_total_income().toFixed(2) + " €"
            expenseSummary.text = root.budgetManager.get_total_expenses().toFixed(2) + " €"
            balanceLabel.text = root.budgetManager.get_balance().toFixed(2) + " €"
            balanceLabel.color = root.budgetManager.get_balance() >= 0 ? "#4CAF50" : "#F44336"
        }
    }
}