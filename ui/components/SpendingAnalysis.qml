import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ScrollView {
    id: root
    clip: true

    property var spendingAnalyzer

    ColumnLayout {
        width: parent.width
        spacing: 20

        // En-tête
        Label {
            Layout.fillWidth: true
            text: "Analyse des Dépenses"
            font.pixelSize: 24
            font.bold: true
            horizontalAlignment: Text.AlignHCenter
            padding: 10
        }

        // Section Anomalies
        GroupBox {
            Layout.fillWidth: true
            title: "Anomalies Détectées"

            ColumnLayout {
                width: parent.width

                ListView {
                    Layout.fillWidth: true
                    Layout.preferredHeight: contentHeight
                    Layout.maximumHeight: 300
                    clip: true
                    model: spendingAnalyzer ? spendingAnalyzer.anomalies : []
                    
                    delegate: ItemDelegate {
                        width: parent.width
                        contentItem: ColumnLayout {
                            spacing: 5
                            
                            RowLayout {
                                Layout.fillWidth: true
                                Label {
                                    text: modelData.category
                                    font.bold: true
                                }
                                Label {
                                    text: modelData.amount.toFixed(2) + "€"
                                    color: modelData.type === "high" ? "#e74c3c" : "#2ecc71"
                                }
                                Label {
                                    Layout.fillWidth: true
                                    text: modelData.date
                                    horizontalAlignment: Text.AlignRight
                                }
                            }
                            
                            Label {
                                Layout.fillWidth: true
                                text: "Description: " + modelData.label
                                font.italic: true
                            }
                            
                            Label {
                                Layout.fillWidth: true
                                text: "Score Z: " + modelData.z_score.toFixed(2) + 
                                      " (Plage habituelle: " + modelData.usual_range + "€)"
                                font.pointSize: 10
                                color: "#666"
                            }
                        }
                    }

                    Label {
                        anchors.centerIn: parent
                        visible: parent.count === 0
                        text: "Aucune anomalie détectée"
                        font.italic: true
                        color: "#666"
                    }
                }
            }
        }

        // Section Tendances
        GroupBox {
            Layout.fillWidth: true
            title: "Tendances par Catégorie"

            ColumnLayout {
                width: parent.width

                Repeater {
                    model: spendingAnalyzer ? Object.keys(spendingAnalyzer.trends) : []
                    
                    delegate: ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 5

                        property var categoryData: spendingAnalyzer.trends[modelData]

                        RowLayout {
                            Layout.fillWidth: true
                            Label {
                                text: modelData
                                font.bold: true
                            }
                            Label {
                                text: categoryData.trend
                                color: categoryData.slope > 0 ? "#e74c3c" : "#2ecc71"
                            }
                            Label {
                                Layout.fillWidth: true
                                text: "R² = " + categoryData.r_squared.toFixed(2)
                                horizontalAlignment: Text.AlignRight
                                font.pointSize: 10
                                color: "#666"
                            }
                        }

                        // Affichage des données mensuelles
                        Flow {
                            Layout.fillWidth: true
                            spacing: 10

                            Repeater {
                                model: categoryData.data
                                
                                delegate: Label {
                                    text: modelData.month + ": " + modelData.total.toFixed(2) + "€"
                                    font.pointSize: 10
                                }
                            }
                        }
                    }
                }

                Label {
                    Layout.fillWidth: true
                    visible: spendingAnalyzer && Object.keys(spendingAnalyzer.trends).length === 0
                    text: "Aucune tendance disponible"
                    font.italic: true
                    color: "#666"
                    horizontalAlignment: Text.AlignHCenter
                }
            }
        }

        // Bouton de rafraîchissement
        Button {
            Layout.alignment: Qt.AlignHCenter
            text: "Rafraîchir l'analyse"
            onClicked: {
                if (spendingAnalyzer) {
                    spendingAnalyzer.refresh()
                }
            }
        }
    }
} 