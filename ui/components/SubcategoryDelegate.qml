import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: subcategoryRoot
    height: 30
    color: "transparent"
    
    required property string subcategoryName
    required property int subcategoryId
    signal removeClicked()

    RowLayout {
        anchors.fill: parent
        spacing: 8

        Label {
            text: subcategoryName
            color: "#FFFFFF"
            Layout.fillWidth: true
        }

        Button {
            text: "×"
            width: 24
            height: 24
            onClicked: removeClicked()
        }
    }
} 