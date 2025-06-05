import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import App 1.0

ColumnLayout {
    id: root
    spacing: 16
    Layout.fillWidth: true
    Layout.fillHeight: true

    required property var transactionModel
    required property var categoryModel

    // Propriété pour vérifier l'initialisation
    property bool isReady: applicationData && 
                         applicationData.transactionModel && 
                         applicationData.allCategoriesModel

    // Attendre que les données soient disponibles
    Component.onCompleted: {
        if (!isReady) {
            console.log("TransactionDetails: En attente de l'initialisation des modèles...")
        }
    }

    // Boîte de dialogue de confirmation de suppression
    Dialog {
        id: deleteConfirmDialog
        title: qsTr("Confirmer la suppression")
        modal: true
        standardButtons: Dialog.Ok | Dialog.Cancel
        anchors.centerIn: parent
        
        property int transactionToDelete: -1
        
        onAccepted: {
            if (transactionToDelete >= 0) {
                applicationData.transactionModel.removeTransaction(transactionToDelete)
            }
        }

        ColumnLayout {
            anchors.fill: parent
            spacing: 20

            Label {
                text: qsTr("Êtes-vous sûr de vouloir supprimer cette transaction ?")
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }

            Label {
                text: qsTr("Cette action est irréversible.")
                color: "#F44336"
                font.italic: true
            }
        }
    }

    // Éditeur de transaction
    TransactionEditor {
        id: transactionEditor
        categoryModel: root.categoryModel
        transactionModel: root.transactionModel
    }

    // Contenu principal
    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 16
        enabled: root.enabled

        // Barre de filtres
        Pane {
            Layout.fillWidth: true
            Layout.margins: 8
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
                    onTextChanged: root.transactionModel && root.transactionModel.setFilter(text)
                }

                ComboBox {
                    id: typeFilter
                    model: [qsTr("Tout"), qsTr("Revenus"), qsTr("Dépenses")]
                    Layout.preferredWidth: 150
                    onCurrentIndexChanged: root.transactionModel && root.transactionModel.setTypeFilter(currentIndex)
                }

                ComboBox {
                    id: categoryFilter
                    model: root.categoryModel
                    textRole: "name"
                    Layout.preferredWidth: 200
                    onCurrentIndexChanged: root.transactionModel && root.transactionModel.setCategoryFilter(currentValue)
                }

                ComboBox {
                    id: periodFilter
                    model: [qsTr("Ce mois"), qsTr("3 derniers mois"), qsTr("Cette année"), qsTr("Tout")]
                    Layout.preferredWidth: 150
                    onCurrentIndexChanged: root.transactionModel && root.transactionModel.setPeriodFilter(currentIndex)
                }
            }
        }

        // Liste des transactions
        ListView {
            id: transactionList
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.margins: 8
            clip: true
            spacing: 8
            model: root.transactionModel

            delegate: Rectangle {
                width: transactionList.width
                height: 60
                color: model.type === "income" ? "#1a3d1a" : "#3d1a1a"
                radius: 4

                RowLayout {
                    anchors.fill: parent
                    anchors.margins: 8
                    spacing: 16

                    Label {
                        text: {
                            var date = model.date;
                            return date ? date.toLocaleDateString(Qt.locale("fr_FR"), "dd/MM/yyyy") : "";
                        }
                        Layout.preferredWidth: 100
                        color: "white"
                    }

                    Label {
                        text: model.label
                        Layout.fillWidth: true
                        elide: Text.ElideRight
                        color: "white"
                    }

                    Label {
                        text: model.category
                        Layout.preferredWidth: 150
                        elide: Text.ElideRight
                        color: "white"
                    }

                    Label {
                        text: model.subcategory || ""
                        Layout.preferredWidth: 150
                        elide: Text.ElideRight
                        color: "white"
                    }

                    Label {
                        text: (model.type === "income" ? "+" : "-") + model.amount.toFixed(2) + " €"
                        Layout.preferredWidth: 120
                        horizontalAlignment: Text.AlignRight
                        color: model.type === "income" ? "#90EE90" : "#FFB6C1"
                        font.bold: true
                    }

                    // Boutons d'action
                    RowLayout {
                        spacing: 4
                        Layout.preferredWidth: 70

                        Button {
                            text: "✎"
                            Layout.preferredWidth: 30
                            onClicked: {
                                transactionEditor.open({
                                    id: model.id,
                                    date: model.date,
                                    label: model.label,
                                    amount: model.amount,
                                    category: model.category,
                                    subcategory: model.subcategory,
                                    type: model.type
                                })
                            }
                        }

                        Button {
                            text: "×"
                            Layout.preferredWidth: 30
                            onClicked: {
                                deleteConfirmDialog.transactionToDelete = model.id
                                deleteConfirmDialog.open()
                            }
                        }
                    }
                }
            }
        }

        // Pagination
        RowLayout {
            Layout.fillWidth: true
            Layout.margins: 8

            Label {
                text: qsTr("Total: ") + (root.transactionModel ? root.transactionModel.totalCount : 0) + qsTr(" transactions")
                Layout.fillWidth: true
                color: "#AAAAAA"
            }

            Button {
                text: "←"
                enabled: root.transactionModel && root.transactionModel.currentPage > 1
                onClicked: root.transactionModel && root.transactionModel.previousPage()
            }

            Label {
                text: qsTr("Page ") + (root.transactionModel ? root.transactionModel.currentPage : 1) + 
                      qsTr(" sur ") + (root.transactionModel ? root.transactionModel.totalPages : 1)
                color: "#FFFFFF"
            }

            Button {
                text: "→"
                enabled: root.transactionModel && root.transactionModel.currentPage < root.transactionModel.totalPages
                onClicked: root.transactionModel && root.transactionModel.nextPage()
            }
        }
    }
}
