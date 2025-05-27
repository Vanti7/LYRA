import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: root
    width: parent.width
    height: 40

    property int expenseId
    property string label
    property real amount
    property string updatedAt
    property string category

    signal requestDelete() // 👈 Idem

    Row {
        spacing: 10

        Label {
            text: root.label
            width: 150
            color: "white"
        }

        Label {
            text: root.amount.toFixed(2) + " €"
            width: 100
            color: "orange"
        }

        Label {
            text: root.category
            width: 100
            color: "lightblue"
        }

        Label {
            text: root.updatedAt
            width: 150
            color: "gray"
        }

        Button {
            text: "Supprimer"
            onClicked: root.requestDelete()
        }
    }
}
