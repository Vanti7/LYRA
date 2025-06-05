import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCharts
import App 1.0
import Components

ApplicationWindow {
    id: root
    visible: true
    width: 1200
    height: 700
    minimumWidth: 1000
    minimumHeight: 600
    title: "Lyra - Gestion de budget"
    color: "#1E1E1E"  // Fond sombre uniforme

    // Propriété pour suivre l'état des modèles
    property bool modelsReady: false

    // Timer de sécurité pour le chargement
    Timer {
        id: loadingTimeout
        interval: 5000  // 5 secondes maximum
        repeat: false
        running: true
        onTriggered: {
            console.log("Timeout de chargement atteint, forçage de l'affichage")
            root.modelsReady = true
            mainContent.visible = true
            loadingIndicator.visible = false
        }
    }

    // Attendre que les données soient disponibles
    Connections {
        target: applicationData
        function onModelsReady() {
            console.log("Signal modelsReady reçu")
            loadingTimeout.stop()  // Arrêter le timer si tout est chargé normalement
            root.modelsReady = true
            mainContent.visible = true
            loadingIndicator.visible = false
        }
    }

    // Indicateur de chargement
    BusyIndicator {
        id: loadingIndicator
        anchors.centerIn: parent
        running: !root.modelsReady
        visible: !root.modelsReady
    }

    // Message d'erreur de chargement
    Label {
        anchors.top: loadingIndicator.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        color: "#666"
        text: qsTr("Chargement des données...")
        visible: !root.modelsReady
    }

    // Contenu principal
    SplitView {
        id: mainContent
        anchors.fill: parent
        orientation: Qt.Horizontal
        visible: root.modelsReady

        handle: Rectangle {
            implicitWidth: 4
            implicitHeight: parent.height
            color: SplitHandle.pressed ? "#666" : "#333"
        }

        // Zone des graphiques (gauche)
        Rectangle {
            id: chartsArea
            SplitView.preferredWidth: root.width * 0.55
            SplitView.minimumWidth: 500
            color: "#1E1E1E"

            BudgetCharts {
                id: budgetCharts
                anchors.fill: parent
                anchors.margins: 16
                visible: root.modelsReady && applicationData && applicationData.chartProvider
                chartData: applicationData ? applicationData.chartProvider : null
            }

            BusyIndicator {
                anchors.centerIn: parent
                running: !budgetCharts.visible
                visible: running
            }
        }

        // Zone de contrôle (droite)
        Rectangle {
            id: controlArea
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
                    Layout.minimumHeight: 100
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
                            Layout.fillWidth: true
                            columns: 2
                            rowSpacing: 8
                            columnSpacing: 16

                            Label {
                                text: qsTr("Total revenus:")
                                color: "#AAAAAA"
                            }
                            Label {
                                id: incomeSummary
                                text: applicationData ? applicationData.totalIncome.toFixed(2) + " €" : "0.00 €"
                                color: "#4CAF50"
                                font.bold: true
                                Layout.fillWidth: true
                                horizontalAlignment: Text.AlignRight
                            }

                            Label {
                                text: qsTr("Total dépenses:")
                                color: "#AAAAAA"
                            }
                            Label {
                                id: expenseSummary
                                text: applicationData ? applicationData.totalExpenses.toFixed(2) + " €" : "0.00 €"
                                color: "#F44336"
                                font.bold: true
                                Layout.fillWidth: true
                                horizontalAlignment: Text.AlignRight
                            }

                            // Solde
                            Label {
                                text: qsTr("Solde:")
                                color: "#FFFFFF"
                                font.bold: true
                            }
                            Label {
                                id: balanceLabel
                                text: applicationData ? applicationData.balance.toFixed(2) + " €" : "0.00 €"
                                color: applicationData && applicationData.balance >= 0 ? "#4CAF50" : "#F44336"
                                font.bold: true
                                font.pixelSize: 16
                                Layout.fillWidth: true
                                horizontalAlignment: Text.AlignRight
                            }

                            // Solde épargne
                            Label {
                                text: qsTr("Solde épargne:")
                                color: "#FFFFFF"
                                font.bold: true
                            }
                            Label {
                                id: savingsLabel
                                text: applicationData ? applicationData.total_savings.toFixed(2) + " €" : "0.00 €"
                                color: "#4CAF50"
                                font.bold: true
                                font.pixelSize: 16
                                Layout.fillWidth: true
                                horizontalAlignment: Text.AlignRight
                            }

                            // Objectif épargne
                            RowLayout {
                                Layout.columnSpan: 2
                                Layout.fillWidth: true
                                spacing: 16

                                Label {
                                    text: qsTr("Objectif épargne:")
                                    color: "#FFFFFF"
                                }

                                TextField {
                                    id: savingsTargetField
                                    Layout.preferredWidth: 120
                                    text: {
                                        if (applicationData && applicationData.budgetManager && 
                                            applicationData.budgetManager.savings_target !== undefined) {
                                            return applicationData.budgetManager.savings_target.toFixed(2)
                                        }
                                        return "0.00"
                                    }
                                    color: "#FFFFFF"
                                    horizontalAlignment: Text.AlignRight
                                    validator: DoubleValidator {
                                        bottom: 0
                                        decimals: 2
                                        notation: DoubleValidator.StandardNotation
                                    }
                                    onEditingFinished: {
                                        if (applicationData && applicationData.budgetManager) {
                                            applicationData.budgetManager.set_savings_target(parseFloat(text))
                                        }
                                    }
                                    background: Rectangle {
                                        color: "#2C2C2C"
                                        border.color: parent.activeFocus ? "#4CAF50" : "#3C3C3C"
                                        radius: 4
                                    }
                                }

                                Label {
                                    text: "€"
                                    color: "#FFFFFF"
                                }

                                // Barre de progression
                                ProgressBar {
                                    Layout.fillWidth: true
                                    from: 0
                                    to: (applicationData && applicationData.budgetManager && 
                                        applicationData.budgetManager.savings_target !== undefined && 
                                        applicationData.budgetManager.savings_target > 0) ? 
                                        applicationData.budgetManager.savings_target : 100
                                    value: applicationData ? applicationData.total_savings : 0
                                    background: Rectangle {
                                        color: "#2C2C2C"
                                        radius: 4
                                    }
                                    contentItem: Rectangle {
                                        width: parent.visualPosition * parent.width
                                        height: parent.height
                                        radius: 4
                                        color: "#4CAF50"
                                    }
                                }
                            }
                        }
                    }
                }

                // Zone d'onglets
                TabBar {
                    id: rightTabBar
                    Layout.fillWidth: true
                    position: TabBar.Header
                    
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
                    TabButton {
                        text: qsTr("Analyse")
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
                        ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                        
                        ColumnLayout {
                            width: parent.width
                            spacing: 16

                            GroupBox {
                                title: qsTr("Nouvelle transaction")
                                Layout.fillWidth: true
                                Layout.minimumHeight: 250
                                Layout.minimumWidth: 300
                                Layout.margins: 8
                                
                                TransactionForm {
                                    anchors.fill: parent
                                    anchors.margins: 8
                                }
                            }
                        }
                    }

                    // Onglet Détails
                    TransactionDetails {
                        transactionModel: applicationData ? applicationData.transactionModel : null
                        categoryModel: applicationData ? applicationData.allCategoriesModel : null
                    }

                    // Onglet Catégories
                    CategoryManager {
                        incomeModel: applicationData ? applicationData.categoryIncomeModel : null
                        expenseModel: applicationData ? applicationData.categoryExpenseModel : null
                    }

                    // Onglet Analyse
                    SpendingAnalysis {
                        spendingAnalyzer: applicationData ? applicationData.spendingAnalyzer : null
                    }
                }
            }
        }
    }

    // Dialogs de confirmation
    Dialogs {
        id: confirmDialog
        onConfirm: applicationData && applicationData.budgetManager.reset_data()
    }

    // Mise à jour des données
    Connections {
        target: applicationData
        enabled: applicationData !== null
        function onDataChanged() {
            if (!applicationData) return
            incomeSummary.text = applicationData.totalIncome.toFixed(2) + " €"
            expenseSummary.text = applicationData.totalExpenses.toFixed(2) + " €"
            balanceLabel.text = applicationData.balance.toFixed(2) + " €"
            balanceLabel.color = applicationData.balance >= 0 ? "#4CAF50" : "#F44336"
            savingsLabel.text = applicationData.total_savings.toFixed(2) + " €"
        }
    }
}