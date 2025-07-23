import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: root
    spacing: 16
    Layout.fillWidth: true
    Layout.fillHeight: true

    // Propriété pour vérifier l'initialisation
    property bool isReady: applicationData && applicationData.bankManager

    // Attendre que les données soient disponibles
    Component.onCompleted: {
        console.log("BankManager: Composant chargé")
        console.log("BankManager: applicationData =", applicationData)
        console.log("BankManager: bankManager =", applicationData ? applicationData.bankManager : "null")
        if (!isReady) {
            console.log("BankManager: En attente de l'initialisation du gestionnaire bancaire...")
        } else {
            console.log("BankManager: Gestionnaire bancaire prêt")
        }
    }

    // Indicateur de débogage
    Rectangle {
        Layout.fillWidth: true
        height: 30
        color: "#FF4444"
        visible: true
        
        Label {
            anchors.centerIn: parent
            text: "DEBUG: BankManager chargé - " + (isReady ? "Prêt" : "En attente")
            color: "#FFFFFF"
            font.bold: true
        }
    }

    // Contenu principal
    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 16
        enabled: root.enabled

        // En-tête
        Label {
            text: qsTr("Gestion Bancaire")
            font.pixelSize: 20
            font.bold: true
            color: "#FFFFFF"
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
                        model: ["France", "Allemagne", "Espagne", "Italie", "Pays-Bas"]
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

                // Mise à jour de la liste des banques quand le pays change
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
                        }
                    }
                }

                // Bouton de connexion
                Button {
                    text: qsTr("Se connecter à la banque")
                    Layout.fillWidth: true
                    enabled: bankCombo.currentText && !applicationData.bankManager.isConnected
                    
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

                // Bouton de synchronisation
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
            }
        }

        // Section des transactions bancaires
        GroupBox {
            title: qsTr("Transactions Bancaires")
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: applicationData && applicationData.bankManager && applicationData.bankManager.isConnected

            ColumnLayout {
                anchors.fill: parent
                spacing: 12

                // Liste des transactions
                ListView {
                    id: transactionsList
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    model: applicationData && applicationData.bankManager ? applicationData.bankManager.transactionsModel : null
                    
                    delegate: Rectangle {
                        width: transactionsList.width
                        height: 60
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
                                    text: model.description || "Transaction"
                                    color: "#FFFFFF"
                                    font.bold: true
                                }

                                Label {
                                    text: model.date || ""
                                    color: "#CCCCCC"
                                    font.pixelSize: 12
                                }
                            }

                            Label {
                                text: (model.amount || 0).toFixed(2) + " €"
                                color: (model.amount || 0) >= 0 ? "#4CAF50" : "#F44336"
                                font.bold: true
                                Layout.alignment: Qt.AlignRight
                            }
                        }
                    }
                }

                // Bouton d'import des transactions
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