import QtQuick 2.15
import QtQuick.Controls 6.5
import QtQuick.Layouts 1.15

Item {
    id: categoryManagerRoot

    ColumnLayout {
        anchors.fill: parent
        spacing: 16

        Text {
            text: qsTr("Gestion des catégories")
            font.bold: true
            font.pixelSize: 20
            Layout.alignment: Qt.AlignHCenter
        }

        // Conteneur des deux listes
        RowLayout {
            spacing: 32
            Layout.fillWidth: true
            Layout.fillHeight: true

            // Catégories de dépenses
            Pane {
                Layout.fillWidth: true
                Layout.fillHeight: true

                ColumnLayout {
                    anchors.fill: parent
                    spacing: 8

                    Label {
                        text: qsTr("Dépenses")
                        font.bold: true
                        font.pixelSize: 16
                    }

                    ListView {
                        id: expenseList
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        model: applicationData.categoryExpenseModel
                        spacing: 4
                        clip: true

                        delegate: ItemDelegate {
                            required property string name
                            required property int id
                            width: parent.width
                            contentItem: RowLayout {
                                Label {
                                    text: name
                                    Layout.fillWidth: true
                                }
                                Button {
                                    text: "✕"
                                    implicitWidth: 30
                                    onClicked: applicationData.categoryExpenseModel.delete(id)
                                }
                            }
                        }
                    }
                }
            }

            // Séparateur vertical
            Rectangle {
                Layout.fillHeight: true
                implicitWidth: 1
                color: "#20000000"
            }

            // Catégories de revenus
            Pane {
                Layout.fillWidth: true
                Layout.fillHeight: true

                ColumnLayout {
                    anchors.fill: parent
                    spacing: 8

                    Label {
                        text: qsTr("Revenus")
                        font.bold: true
                        font.pixelSize: 16
                    }

                    ListView {
                        id: incomeList
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        model: applicationData.categoryIncomeModel
                        spacing: 4
                        clip: true

                        delegate: ItemDelegate {
                            required property string name
                            required property int id
                            width: parent.width
                            contentItem: RowLayout {
                                Label {
                                    text: name
                                    Layout.fillWidth: true
                                }
                                Button {
                                    text: "✕"
                                    implicitWidth: 30
                                    onClicked: applicationData.categoryIncomeModel.delete(id)
                                }
                            }
                        }
                    }
                }
            }
        }

        // Formulaire unique d'ajout de catégorie
        Pane {
            Layout.fillWidth: true
            Layout.margins: 8

            RowLayout {
                width: parent.width
                spacing: 8

                TextField {
                    id: newCategoryName
                    placeholderText: qsTr("Nouvelle catégorie")
                    Layout.fillWidth: true
                    onAccepted: addButton.clicked()
                }

                ComboBox {
                    id: categoryType
                    model: [
                        {text: qsTr("Dépense"), value: "depense"},
                        {text: qsTr("Revenu"), value: "revenu"}
                    ]
                    textRole: "text"
                    valueRole: "value"
                    implicitWidth: 120
                }

                Button {
                    id: addButton
                    text: qsTr("Ajouter")
                    enabled: newCategoryName.text.trim() !== ""
                    onClicked: {
                        if (newCategoryName.text.trim() !== "") {
                            if (categoryType.currentValue === "depense") {
                                applicationData.categoryExpenseModel.add(newCategoryName.text.trim())
                            } else {
                                applicationData.categoryIncomeModel.add(newCategoryName.text.trim())
                            }
                            newCategoryName.text = ""
                        }
                    }
                }
            }
        }
    }
}