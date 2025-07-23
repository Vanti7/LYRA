import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window
import QtCharts
import App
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
                        text: qsTr("Banques")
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

                    // Onglet Banques
                    Item {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        
                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: 16
                            spacing: 16

                            // En-tête
                            Label {
                                text: qsTr("Gestion Bancaire - GoCardless")
                                font.pixelSize: 20
                                font.bold: true
                                color: "#FFFFFF"
                            }

                            // Indicateur de débogage
                            Rectangle {
                                Layout.fillWidth: true
                                height: 30
                                color: "#FF4444"
                                visible: true
                                
                                Label {
                                    anchors.centerIn: parent
                                    text: "DEBUG: Interface bancaire chargée"
                                    color: "#FFFFFF"
                                    font.bold: true
                                }
                            }

                            // Section de configuration GoCardless
                            GroupBox {
                                title: qsTr("Connexion Bancaire GoCardless")
                                Layout.fillWidth: true
                                visible: true
                                
                                ColumnLayout {
                                    anchors.fill: parent
                                    spacing: 8

                                    Label {
                                        text: qsTr("🔒 Connexion bancaire via GoCardless")
                                        color: "#FFFFFF"
                                        font.bold: true
                                    }

                                    Label {
                                        text: qsTr("Lyra utilise exclusivement l'API GoCardless pour l'intégration bancaire.")
                                        color: "#CCCCCC"
                                        font.pixelSize: 12
                                        wrapMode: Text.WordWrap
                                    }

                                    Rectangle {
                                        Layout.fillWidth: true
                                        height: 1
                                        color: "#333333"
                                    }

                                    Label {
                                        text: qsTr("Configuration requise :")
                                        color: "#FFFFFF"
                                        font.bold: true
                                    }

                                    Label {
                                        text: qsTr("1. Créez un compte sur https://manage.gocardless.com")
                                        color: "#CCCCCC"
                                        font.pixelSize: 12
                                    }

                                    Label {
                                        text: qsTr("2. Obtenez votre token d'accès")
                                        color: "#CCCCCC"
                                        font.pixelSize: 12
                                    }

                                    Label {
                                        text: qsTr("3. Créez un fichier .env avec GOCARDLESS_ACCESS_TOKEN=votre_token")
                                        color: "#CCCCCC"
                                        font.pixelSize: 12
                                    }

                                    Label {
                                        text: qsTr("4. Redémarrez l'application")
                                        color: "#CCCCCC"
                                        font.pixelSize: 12
                                    }

                                    Rectangle {
                                        Layout.fillWidth: true
                                        height: 1
                                        color: "#333333"
                                    }

                                    Label {
                                        text: qsTr("Statut : ") + (applicationData && applicationData.bankManager && applicationData.bankManager.isConnected ? 
                                              qsTr("Connecté") : qsTr("Token GoCardless requis"))
                                        color: applicationData && applicationData.bankManager && applicationData.bankManager.isConnected ? 
                                               "#4CAF50" : "#F44336"
                                        font.bold: true
                                    }

                                    Label {
                                        text: qsTr("Aucun mode démonstration - GoCardless uniquement")
                                        color: "#FFA500"
                                        font.pixelSize: 11
                                        font.italic: true
                                    }
                                }
                            }

                            // Section de connexion bancaire
                            GroupBox {
                                title: qsTr("Connexion Bancaire")
                                Layout.fillWidth: true
                                
                                ColumnLayout {
                                    anchors.fill: parent
                                    spacing: 12

                                    // Sélection du pays
                                    RowLayout {
                                        Layout.fillWidth: true
                                        
                                        Label {
                                            text: qsTr("Pays :")
                                            color: "#FFFFFF"
                                        }
                                        
                                        ComboBox {
                                            id: countryCombo
                                            Layout.fillWidth: true
                                            model: [
                                                "France", "Allemagne", "Espagne", "Italie", "Pays-Bas",
                                                "Belgique", "Autriche", "Finlande", "Norvège", "Suède",
                                                "Danemark", "Portugal", "Pologne", "République Tchèque",
                                                "Hongrie", "Slovaquie", "Slovénie", "Estonie", "Lettonie",
                                                "Lituanie", "Malte", "Chypre", "Luxembourg", "Irlande",
                                                "Royaume-Uni"
                                            ]
                                            currentIndex: 0
                                            onCurrentTextChanged: {
                                                if (applicationData && applicationData.bankManager) {
                                                    applicationData.bankManager.loadBanks(currentText)
                                                }
                                            }
                                        }
                                    }

                                    // Sélection de la banque
                                    RowLayout {
                                        Layout.fillWidth: true
                                        
                                        Label {
                                            text: qsTr("Banque :")
                                            color: "#FFFFFF"
                                        }
                                        
                                        ComboBox {
                                            id: bankCombo
                                            Layout.fillWidth: true
                                            model: []
                                            enabled: model.length > 0
                                            onCurrentTextChanged: {
                                                if (currentText && applicationData && applicationData.bankManager) {
                                                    applicationData.bankManager.selectBank(currentText)
                                                }
                                            }
                                        }
                                    }

                                    // Mise à jour de la liste des banques
                                    Connections {
                                        target: applicationData ? applicationData.bankManager : null
                                        function onAvailableBanksChanged() {
                                            if (applicationData && applicationData.bankManager) {
                                                var banks = applicationData.bankManager.availableBanks
                                                var bankNames = []
                                                for (var i = 0; i < banks.length; i++) {
                                                    bankNames.push(banks[i].name)
                                                }
                                                bankCombo.model = bankNames
                                                console.log("Banques mises à jour dans l'interface:", bankNames.length)
                                            }
                                        }
                                    }

                                    // Bouton de connexion
                                    Button {
                                        text: qsTr("Se connecter à la banque")
                                        Layout.fillWidth: true
                                        enabled: bankCombo.currentText && applicationData && applicationData.bankManager && !applicationData.bankManager.isConnected
                                        
                                        onClicked: {
                                            if (applicationData && applicationData.bankManager) {
                                                applicationData.bankManager.connectToBank()
                                            }
                                        }
                                    }

                                    // Statut de connexion
                                    Label {
                                        text: applicationData && applicationData.bankManager && applicationData.bankManager.isConnected ? 
                                              qsTr("✅ Connecté") : qsTr("❌ Non connecté")
                                        color: applicationData && applicationData.bankManager && applicationData.bankManager.isConnected ? 
                                               "#4CAF50" : "#F44336"
                                        font.bold: true
                                    }
                                }
                            }

                            // Section des comptes
                            GroupBox {
                                title: qsTr("Comptes Bancaires")
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                visible: applicationData && applicationData.bankManager && applicationData.bankManager.isConnected

                                ColumnLayout {
                                    anchors.fill: parent
                                    spacing: 12

                                    // Liste des comptes
                                    ListView {
                                        id: accountsList
                                        Layout.fillWidth: true
                                        Layout.fillHeight: true
                                        model: applicationData && applicationData.bankManager ? applicationData.bankManager.accountsModel : null
                                        
                                        delegate: Rectangle {
                                            width: accountsList.width
                                            height: 80
                                            color: "#2C2C2C"
                                            radius: 4
                                            
                                            RowLayout {
                                                anchors.fill: parent
                                                anchors.margins: 12
                                                spacing: 12

                                                ColumnLayout {
                                                    Layout.fillWidth: true
                                                    spacing: 4

                                                    Label {
                                                        text: model.name || "Compte"
                                                        color: "#FFFFFF"
                                                        font.bold: true
                                                    }

                                                    Label {
                                                        text: model.account_number || model.iban || ""
                                                        color: "#CCCCCC"
                                                        font.pixelSize: 12
                                                    }

                                                    Label {
                                                        text: model.type || ""
                                                        color: "#999999"
                                                        font.pixelSize: 11
                                                    }
                                                }

                                                ColumnLayout {
                                                    Layout.alignment: Qt.AlignRight
                                                    spacing: 4

                                                    Label {
                                                        text: (model.balance || 0).toFixed(2) + " €"
                                                        color: "#FFFFFF"
                                                        font.bold: true
                                                        font.pixelSize: 16
                                                    }

                                                    Label {
                                                        text: model.currency || "EUR"
                                                        color: "#CCCCCC"
                                                        font.pixelSize: 12
                                                    }
                                                }
                                            }
                                        }
                                    }

                                    // Boutons d'action
                                    RowLayout {
                                        Layout.fillWidth: true
                                        spacing: 8

                                        Button {
                                            text: qsTr("Synchroniser les comptes")
                                            Layout.fillWidth: true
                                            enabled: applicationData && applicationData.bankManager && applicationData.bankManager.isConnected
                                            
                                            onClicked: {
                                                if (applicationData && applicationData.bankManager) {
                                                    applicationData.bankManager.syncAccounts()
                                                }
                                            }
                                        }

                                        Button {
                                            text: qsTr("Importer les transactions")
                                            Layout.fillWidth: true
                                            enabled: applicationData && applicationData.bankManager && applicationData.bankManager.isConnected
                                            
                                            onClicked: {
                                                if (applicationData && applicationData.bankManager) {
                                                    applicationData.bankManager.importTransactions()
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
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