import QtQuick 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: topBar
    height: 56
    color: "#0A0E14"

    property string systemTime: "—"
    property string systemStatus: "ONLINE"
    property int targetCount: 0

    Rectangle {
        anchors.bottom: parent.bottom
        width: parent.width
        height: 1
        color: "#00D4FF"
        opacity: 0.3
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 16
        anchors.rightMargin: 16
        spacing: 12

        // Logo / Title
        Rectangle {
            Layout.preferredWidth: 220
            Layout.fillHeight: true
            color: "transparent"

            Row {
                anchors.verticalCenter: parent.verticalCenter
                spacing: 10

                Rectangle {
                    width: 32
                    height: 32
                    radius: 4
                    color: "#001A2E"
                    border.width: 1
                    border.color: "#00D4FF"

                    Text {
                        anchors.centerIn: parent
                        text: "⍟"
                        color: "#00D4FF"
                        font.pixelSize: 18
                        font.bold: true
                    }
                }

                Column {
                    spacing: 1
                    Text {
                        text: "FK-2000 SKK"
                        color: "#00D4FF"
                        font.pixelSize: 15
                        font.bold: true
                        font.family: "Segoe UI"
                    }
                    Text {
                        text: "SÖWEŞ DOLANDYRYŞ KOMPLEKSI"
                        color: "#4A90D9"
                        font.pixelSize: 9
                        font.family: "Segoe UI"
                        font.letterSpacing: 1
                    }
                }
            }
        }

        // Spacer
        Item { Layout.fillWidth: true }

        // System status indicators
        Rectangle {
            Layout.preferredHeight: 36
            Layout.preferredWidth: 120
            color: "#0D1B2A"
            radius: 4
            border.width: 1
            border.color: systemStatus === "ONLINE" ? "#00E676" : "#FF9100"

            Row {
                anchors.centerIn: parent
                spacing: 6
                Rectangle {
                    width: 8; height: 8; radius: 4
                    anchors.verticalCenter: parent.verticalCenter
                    color: systemStatus === "ONLINE" ? "#00E676" : "#FF9100"
                }
                Text {
                    text: "STATUS: " + systemStatus
                    color: "#E0E0E0"
                    font.pixelSize: 11
                    font.family: "Consolas"
                    font.bold: true
                }
            }
        }

        // Target count
        Rectangle {
            Layout.preferredHeight: 36
            Layout.preferredWidth: 140
            color: "#0D1B2A"
            radius: 4
            border.width: 1
            border.color: "#FF9100"

            Row {
                anchors.centerIn: parent
                spacing: 6
                Text {
                    text: "🎯"
                    font.pixelSize: 14
                    anchors.verticalCenter: parent.verticalCenter
                }
                Text {
                    text: "NYŞANLAR: " + targetCount
                    color: "#FFD54F"
                    font.pixelSize: 11
                    font.family: "Consolas"
                    font.bold: true
                    anchors.verticalCenter: parent.verticalCenter
                }
            }
        }

        // Time
        Rectangle {
            Layout.preferredHeight: 36
            Layout.preferredWidth: 200
            color: "#0D1B2A"
            radius: 4
            border.width: 1
            border.color: "#4A90D9"

            Row {
                anchors.centerIn: parent
                spacing: 6
                Text {
                    text: "🕐"
                    font.pixelSize: 14
                    anchors.verticalCenter: parent.verticalCenter
                }
                Text {
                    text: systemTime
                    color: "#4FC3F7"
                    font.pixelSize: 12
                    font.family: "Consolas"
                    font.bold: true
                    anchors.verticalCenter: parent.verticalCenter
                }
            }
        }

        // System buttons
        Rectangle {
            Layout.preferredWidth: 160
            Layout.preferredHeight: 36

            RowLayout {
                anchors.fill: parent
                spacing: 6

                Rectangle {
                    Layout.preferredWidth: 70
                    Layout.fillHeight: true
                    color: "#0D1B2A"
                    radius: 4
                    border.width: 1
                    border.color: "#00D4FF"

                    Text {
                        anchors.centerIn: parent
                        text: "⚙ SAZ"
                        color: "#00D4FF"
                        font.pixelSize: 10
                        font.family: "Segoe UI"
                        font.bold: true
                    }

                    MouseArea {
                        anchors.fill: parent
                        hoverEnabled: true
                        onEntered: parent.color = "#001A2E"
                        onExited: parent.color = "#0D1B2A"
                        onClicked: { /* settings */ }
                    }
                }

                Rectangle {
                    Layout.preferredWidth: 80
                    Layout.fillHeight: true
                    color: "#0D1B2A"
                    radius: 4
                    border.width: 1
                    border.color: "#00D4FF"

                    Text {
                        anchors.centerIn: parent
                        text: "⏸ PAUZA"
                        color: "#FFD54F"
                        font.pixelSize: 10
                        font.family: "Segoe UI"
                        font.bold: true
                    }

                    MouseArea {
                        anchors.fill: parent
                        hoverEnabled: true
                        onEntered: parent.color = "#001A2E"
                        onExited: parent.color = "#0D1B2A"
                        onClicked: backend.toggle_pause()
                    }
                }
            }
        }
    }
}
