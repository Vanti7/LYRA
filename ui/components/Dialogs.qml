import QtQuick 2.15
import QtQuick.Controls 2.15

// Reusable confirmation dialog
Dialog {
    id: confirmDialogComponent

    property string message: qsTr("Êtes-vous sûr ?")
    signal confirm()

    title: qsTr("Confirmation")
    standardButtons: Dialog.Yes | Dialog.No

    contentItem: Text {
        id: messageText
        text: confirmDialogComponent.message
        wrapMode: Text.Wrap
        horizontalAlignment: Text.AlignHCenter
    }

    onAccepted: {
        confirmDialogComponent.confirm()
    }
}
