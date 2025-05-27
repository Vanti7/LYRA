import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Column {
    id: expenseForm
    spacing: 12
    width: parent ? parent.width : 300

    TextField {
        id: labelField
        placeholderText: qsTr("Libellé")
        width: parent.width
    }

    TextField {
        id: amountField
        placeholderText: qsTr("Montant")
        width: parent.width
        inputMethodHints: Qt.ImhFormattedNumbersOnly
        validator: DoubleValidator {
            bottom: 0
            decimals: 2
            notation: DoubleValidator.StandardNotation
        }
    }

    ComboBox {
        id: categoryCombo
        width: parent.width
        model: applicationData.categoryExpenseModel
        textRole: "name"
        valueRole: "name"
        currentIndex: 0
        editable: false
        displayText: currentText
    }

    Button {
        id: addButton
        text: qsTr("Ajouter la dépense")
        width: parent.width
        enabled: labelField.text.trim() !== "" && 
                amountField.text.trim() !== "" && 
                categoryCombo.currentValue !== ""
        
        onClicked: {
            applicationData.budgetManager.add_expense(
                labelField.text.trim(),
                parseFloat(amountField.text.replace(",", ".")),
                categoryCombo.currentValue
            )
            labelField.text = ""
            amountField.text = ""
            categoryCombo.currentIndex = 0
        }
    }
}