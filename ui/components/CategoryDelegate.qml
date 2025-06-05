import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: categoryRoot
    height: 40
    color: "transparent"
    
    required property var category
    required property string categoryName
    required property int categoryId
    signal removeClicked()

    RowLayout {
        anchors.fill: parent
        spacing: 8

        Label {
            text: categoryName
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