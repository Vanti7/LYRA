import QtQuick 2.15
import QtQuick.Controls 2.15

// Reusable confirmation dialog
Dialog {
    id: confirmDialogComponent

    // Properties to customize message and callback
    property alias message: messageText.text
    property var onConfirm: function() {}

    title: qsTr("Confirmation")
    standardButtons: Dialog.Yes | Dialog.No

    contentItem: Text {
        id: messageText
        text: qsTr("Are you sure?")
        wrapMode: Text.Wrap
        horizontalAlignment: Text.AlignHCenter
    }

    onAccepted: {
        // Execute the passed callback
        if (onConfirm) onConfirm()
    }
}
