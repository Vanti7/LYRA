import QtQuick 2.15
import QtQuick.Controls 2.15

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
    }

    ComboBox {
        id: categoryCombo
        width: parent.width
        model: CategoryExpense_model // This is exposed globally via setContextProperty
        textRole: "name"
        valueRole: "id"
        currentIndex: 0
        editable: false
        displayText: currentText
    }

    Button {
        text: qsTr("Ajouter la dépense")
        width: parent.width
        onClicked: {
            // TODO: Complete this to add expense
        }
    }
}