import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

ItemDelegate {
    id: root
    height: 40
    
    required property var category
    required property string categoryName
    required property int categoryId
    signal removeClicked()

    background: Rectangle {
        color: root.hovered ? "#3C3C3C" : "transparent"
        radius: 4
    }

    contentItem: RowLayout {
        spacing: 8
        
        Label {
            text: root.categoryName
            color: "#FFFFFF"
            font.pixelSize: 14
            Layout.fillWidth: true
            elide: Text.ElideRight
        }
        
        Button {
            text: "✕"
            flat: true
            implicitWidth: 30
            implicitHeight: 30
            
            contentItem: Text {
                text: parent.text
                color: parent.hovered ? "#FF5252" : "#CCCCCC"
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
            }
            
            background: Rectangle {
                color: parent.hovered ? "#3C3C3C" : "transparent"
                radius: 4
            }
            
            onClicked: root.removeClicked()
        }
    }
} 