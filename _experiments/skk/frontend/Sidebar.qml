import QtQuick 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: sidebar
    width: 64
    color: "#060A10"

    property int activeIndex: 0

    Rectangle {
        anchors.right: parent.right
        width: 1
        height: parent.height
        color: "#00D4FF"
        opacity: 0.2
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 2
        anchors.topMargin: 8

        // Navigation items
        Repeater {
            model: ListModel {
                ListElement { icon: "◉"; label: "Radar" }
                ListElement { icon: "🎯"; label: "Nyşan" }
                ListElement { icon: "🗺"; label: "Karta" }
                ListElement { icon: "⚔"; label: "Söweş" }
                ListElement { icon: "📡"; label: "RLS" }
                ListElement { icon: "🔫"; label: "Atyş" }
                ListElement { icon: "📊"; label: "Hasabat" }
                ListElement { icon: "⚙"; label: "Sazlama" }
            }

            delegate: Rectangle {
                Layout.preferredWidth: sidebar.width
                Layout.preferredHeight: 56
                color: activeIndex === index ? "#0A2030" : "transparent"

                Rectangle {
                    anchors.left: parent.left
                    width: 3
                    height: parent.height
                    color: activeIndex === index ? "#00D4FF" : "transparent"
                }

                ColumnLayout {
                    anchors.centerIn: parent
                    spacing: 2

                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: model.icon
                        color: activeIndex === index ? "#00D4FF" : "#4A6A8A"
                        font.pixelSize: 18
                    }
                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: model.label
                        color: activeIndex === index ? "#00D4FF" : "#4A6A8A"
                        font.pixelSize: 8
                        font.family: "Segoe UI"
                        font.bold: activeIndex === index
                    }
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    onEntered: if (activeIndex !== index) parent.color = "#0A1628"
                    onExited: if (activeIndex !== index) parent.color = "transparent"
                    onClicked: activeIndex = index
                }
            }
        }

        Item { Layout.fillHeight: true }

        // Bottom status
        Rectangle {
            Layout.preferredWidth: sidebar.width
            Layout.preferredHeight: 48
            color: "transparent"

            ColumnLayout {
                anchors.centerIn: parent
                spacing: 2
                Text {
                    Layout.alignment: Qt.AlignHCenter
                    text: "⏻"
                    color: "#00E676"
                    font.pixelSize: 14
                }
                Text {
                    Layout.alignment: Qt.AlignHCenter
                    text: "ON"
                    color: "#00E676"
                    font.pixelSize: 8
                    font.family: "Consolas"
                    font.bold: true
                }
            }
        }
    }
}
