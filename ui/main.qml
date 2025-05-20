// ui/main.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

ApplicationWindow {
    visible: true
    width: 400
    height: 500
    title: "Lyra - Budget"

    ColumnLayout {
        anchors.centerIn: parent
        spacing: 16

        Text {
            text: "Bienvenue sur Lyra"
            font.pixelSize: 24
            horizontalAlignment: Text.AlignHCenter
            Layout.alignment: Qt.AlignHCenter
        }

        TextField {
            placeholderText: "Salaire"
            inputMethodHints: Qt.ImhDigitsOnly
            onAccepted: budgetManager.setSalary(text)
        }

        TextField {
            placeholderText: "Total charges"
            inputMethodHints: Qt.ImhDigitsOnly
            onAccepted: budgetManager.setExpenses(text)
        }

        Rectangle {
            width: parent.width
            height: 2
            color: "lightgray"
        }

        Text {
            text: "Reste : " + budgetManager.remaining + " €"
            font.pixelSize: 20
            color: "green"
            Layout.alignment: Qt.AlignHCenter
        }
    }
}
