import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: root
    width: parent.width
    height: 40

    property int incomeId
    property string label
    property real amount
    property string updatedAt

    signal requestDelete() // 👈 Nécessaire pour pouvoir utiliser `onRequestDelete`

    Row {
        spacing: 10

        Label {
            text: label
            width: 200
            color: "white"
        }

        Label {
            text: amount.toFixed(2) + " €"
            width: 100
            color: "lightgreen"
        }

        Label {
            text: updatedAt
            width: 150
            color: "gray"
        }

        Button {
            text: "Supprimer"
            onClicked: root.requestDelete()
        }
    }
}
