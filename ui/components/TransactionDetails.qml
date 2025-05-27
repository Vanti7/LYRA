import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    width: parent.width
    height: parent.height

    // En-tête avec les filtres et la recherche
    ColumnLayout {
        anchors.fill: parent
        spacing: 16

        // Barre de filtres
        Pane {
            Layout.fillWidth: true
            background: Rectangle {
                color: "#2C2C2C"
                radius: 4
            }

            RowLayout {
                width: parent.width
                spacing: 16

                TextField {
                    id: searchField
                    placeholderText: qsTr("Rechercher...")
                    Layout.fillWidth: true
                }

                ComboBox {
                    id: typeFilter
                    model: [qsTr("Tout"), qsTr("Revenus"), qsTr("Dépenses")]
                    Layout.preferredWidth: 150
                }

                ComboBox {
                    id: categoryFilter
                    model: [qsTr("Toutes catégories")]
                    Layout.preferredWidth: 200
                }

                ComboBox {
                    id: periodFilter
                    model: [qsTr("Ce mois"), qsTr("3 derniers mois"), qsTr("Cette année"), qsTr("Tout")]
                    Layout.preferredWidth: 150
                }
            }
        }

        // Liste des transactions
        ListView {
            id: transactionList
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 8

            // Placeholder en attendant l'implémentation complète
            model: 0

            delegate: Rectangle {
                width: transactionList.width
                height: 60
                color: "#2C2C2C"
                radius: 4

                // Structure pour le futur delegate
                RowLayout {
                    anchors.fill: parent
                    anchors.margins: 8
                    spacing: 16

                    Label {
                        text: qsTr("Date")
                        Layout.preferredWidth: 100
                    }

                    Label {
                        text: qsTr("Description")
                        Layout.fillWidth: true
                    }

                    Label {
                        text: qsTr("Catégorie")
                        Layout.preferredWidth: 150
                    }

                    Label {
                        text: qsTr("Montant")
                        Layout.preferredWidth: 100
                        horizontalAlignment: Text.AlignRight
                    }
                }
            }
        }

        // Pagination (à implémenter)
        RowLayout {
            Layout.fillWidth: true
            Layout.topMargin: 8
            Layout.bottomMargin: 8

            Item { Layout.fillWidth: true }

            Label {
                text: qsTr("Page 1 sur 1")
                color: "#666666"
            }

            Button {
                text: "←"
                enabled: false
            }

            Button {
                text: "→"
                enabled: false
            }
        }
    }
}
