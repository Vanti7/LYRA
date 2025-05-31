import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import QtQuick.Controls.Material 2.15

ColumnLayout {
    id: transactionForm
    spacing: 16
    width: parent.width

    // Style commun pour les champs
    property color fieldBackground: "#2C2C2C"
    property color fieldBorder: "#3C3C3C"
    property color fieldText: "#FFFFFF"
    property color fieldPlaceholder: "#808080"

    // Liste des jours de la semaine
    property var dayNames: ["Lu", "Ma", "Me", "Je", "Ve", "Sa", "Di"]

    // Fonction pour obtenir le nombre de jours dans un mois
    function getDaysInMonth(date) {
        return new Date(date.getFullYear(), date.getMonth() + 1, 0).getDate()
    }

    // Type de transaction
    ComboBox {
        id: typeCombo
        Layout.fillWidth: true
        model: [qsTr("Dépense"), qsTr("Revenu")]
        onCurrentIndexChanged: {
            categoryCombo.model = currentIndex === 0 ? 
                applicationData.categoryExpenseModel : 
                applicationData.categoryIncomeModel
        }
        
        background: Rectangle {
            color: transactionForm.fieldBackground
            border.color: transactionForm.fieldBorder
            radius: 4
        }
        
        contentItem: Text {
            text: typeCombo.displayText
            color: transactionForm.fieldText
            verticalAlignment: Text.AlignVCenter
            leftPadding: 8
        }
    }

    // Libellé
    TextField {
        id: labelField
        Layout.fillWidth: true
        placeholderText: qsTr("Libellé")
        
        background: Rectangle {
            color: transactionForm.fieldBackground
            border.color: transactionForm.fieldBorder
            radius: 4
        }
        
        color: transactionForm.fieldText
        placeholderTextColor: transactionForm.fieldPlaceholder
    }

    // Montant
    TextField {
        id: amountField
        Layout.fillWidth: true
        placeholderText: qsTr("Montant")
        inputMethodHints: Qt.ImhFormattedNumbersOnly
        validator: DoubleValidator {
            bottom: 0
            decimals: 2
            notation: DoubleValidator.StandardNotation
        }
        
        background: Rectangle {
            color: transactionForm.fieldBackground
            border.color: transactionForm.fieldBorder
            radius: 4
        }
        
        color: transactionForm.fieldText
        placeholderTextColor: transactionForm.fieldPlaceholder
    }

    // Catégorie
    ComboBox {
        id: categoryCombo
        Layout.fillWidth: true
        model: applicationData.categoryExpenseModel
        textRole: "name"
        valueRole: "name"
        currentIndex: 0
        
        background: Rectangle {
            color: transactionForm.fieldBackground
            border.color: transactionForm.fieldBorder
            radius: 4
        }
        
        contentItem: Text {
            text: categoryCombo.displayText
            color: transactionForm.fieldText
            verticalAlignment: Text.AlignVCenter
            leftPadding: 8
        }
    }

    // Date et bouton d'ajout
    RowLayout {
        Layout.fillWidth: true
        spacing: 8

        // Bouton de sélection de date
        Button {
            id: dateButton
            Layout.fillWidth: true
            property date selectedDate: new Date()
            
            contentItem: Text {
                text: dateButton.selectedDate.toLocaleDateString(Qt.locale("fr_FR"), "dd/MM/yyyy")
                color: transactionForm.fieldText
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
            }
            
            background: Rectangle {
                color: transactionForm.fieldBackground
                border.color: transactionForm.fieldBorder
                radius: 4
            }
            
            onClicked: datePopup.open()
        }

        // Popup du calendrier
        Popup {
            id: datePopup
            parent: dateButton
            y: dateButton.height + 4
            width: Math.min(parent.width * 2, 300)
            height: 400
            modal: true
            focus: true
            closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
            padding: 8
            
            background: Rectangle {
                color: "#1C1C1C"
                border.color: transactionForm.fieldBorder
                radius: 4
            }

            contentItem: ColumnLayout {
                spacing: 10

                GridLayout {
                    Layout.fillWidth: true
                    columns: 2
                    rowSpacing: 8
                    columnSpacing: 8

                    // Boutons de navigation du mois
                    Button {
                        text: "◀"
                        Layout.preferredWidth: 40
                        
                        contentItem: Text {
                            text: parent.text
                            color: transactionForm.fieldText
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                        
                        background: Rectangle {
                            color: parent.pressed ? "#388E3C" : (parent.hovered ? "#4CAF50" : "#2C2C2C")
                            radius: 4
                        }
                        
                        onClicked: {
                            var newDate = new Date(dateButton.selectedDate)
                            newDate.setMonth(newDate.getMonth() - 1)
                            dateButton.selectedDate = newDate
                        }
                    }

                    Button {
                        text: "▶"
                        Layout.preferredWidth: 40
                        Layout.alignment: Qt.AlignRight
                        
                        contentItem: Text {
                            text: parent.text
                            color: transactionForm.fieldText
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                        
                        background: Rectangle {
                            color: parent.pressed ? "#388E3C" : (parent.hovered ? "#4CAF50" : "#2C2C2C")
                            radius: 4
                        }
                        
                        onClicked: {
                            var newDate = new Date(dateButton.selectedDate)
                            newDate.setMonth(newDate.getMonth() + 1)
                            dateButton.selectedDate = newDate
                        }
                    }

                    // Affichage du mois et de l'année
                    Label {
                        text: dateButton.selectedDate.toLocaleDateString(Qt.locale("fr_FR"), "MMMM yyyy")
                        color: transactionForm.fieldText
                        font.pixelSize: 16
                        Layout.columnSpan: 2
                        Layout.alignment: Qt.AlignHCenter
                    }
                }

                // Grille des jours
                GridLayout {
                    Layout.fillWidth: true
                    columns: 7
                    rowSpacing: 4
                    columnSpacing: 4

                    // En-têtes des jours
                    Repeater {
                        model: transactionForm.dayNames
                        Label {
                            text: modelData
                            color: transactionForm.fieldText
                            Layout.alignment: Qt.AlignHCenter
                            font.pixelSize: 12
                            Layout.fillWidth: true
                        }
                    }

                    // Jours du mois
                    Repeater {
                        model: transactionForm.getDaysInMonth(dateButton.selectedDate)
                        delegate: Button {
                            required property int index
                            text: index + 1
                            Layout.fillWidth: true
                            Layout.preferredHeight: 32
                            
                            contentItem: Text {
                                text: parent.text
                                color: parent.highlighted ? "#FFFFFF" : transactionForm.fieldText
                                horizontalAlignment: Text.AlignHCenter
                                verticalAlignment: Text.AlignVCenter
                            }
                            
                            background: Rectangle {
                                color: parent.highlighted ? "#4CAF50" : 
                                       (parent.hovered ? "#3C3C3C" : "transparent")
                                radius: 4
                            }
                            
                            highlighted: {
                                var currentDate = new Date(dateButton.selectedDate.getFullYear(),
                                                         dateButton.selectedDate.getMonth(),
                                                         index + 1)
                                return currentDate.toDateString() === dateButton.selectedDate.toDateString()
                            }
                            
                            onClicked: {
                                var newDate = new Date(dateButton.selectedDate.getFullYear(),
                                                     dateButton.selectedDate.getMonth(),
                                                     index + 1)
                                dateButton.selectedDate = newDate
                                datePopup.close()
                            }
                        }
                    }
                }

                // Bouton "Aujourd'hui"
                Button {
                    text: qsTr("Aujourd'hui")
                    Layout.fillWidth: true
                    
                    contentItem: Text {
                        text: parent.text
                        color: transactionForm.fieldText
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                    
                    background: Rectangle {
                        color: parent.pressed ? "#388E3C" : (parent.hovered ? "#4CAF50" : "#2C2C2C")
                        radius: 4
                    }
                    
                    onClicked: {
                        dateButton.selectedDate = new Date()
                        datePopup.close()
                    }
                }
            }
        }

        // Bouton d'ajout
        Button {
            id: addButton
            text: "+"
            Layout.preferredWidth: height
            Layout.fillHeight: true
            enabled: labelField.text.trim() !== "" && 
                    amountField.text.trim() !== "" && 
                    categoryCombo.currentValue !== ""
            
            contentItem: Text {
                text: addButton.text
                color: addButton.enabled ? "#FFFFFF" : "#808080"
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
                font.pixelSize: 20
            }
            
            background: Rectangle {
                color: addButton.enabled ? (addButton.pressed ? "#388E3C" : "#4CAF50") : "#2C2C2C"
                radius: 4
            }
            
            onClicked: {
                var dateStr = dateButton.selectedDate.toLocaleDateString(Qt.locale("fr_FR"), "yyyy-MM-dd")
                if (typeCombo.currentIndex === 0) {
                    applicationData.budgetManager.add_expense(
                        labelField.text.trim(),
                        parseFloat(amountField.text.replace(",", ".")),
                        categoryCombo.currentValue,
                        dateStr
                    )
                } else {
                    applicationData.budgetManager.add_income(
                        labelField.text.trim(),
                        parseFloat(amountField.text.replace(",", ".")),
                        categoryCombo.currentValue,
                        dateStr
                    )
                }
                labelField.text = ""
                amountField.text = ""
                categoryCombo.currentIndex = 0
            }
        }
    }
} 