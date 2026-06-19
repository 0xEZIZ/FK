import QtQuick 2.15
import QtQuick.Layouts 1.15
import QtQuick.Window 2.15

Window {
    id: mainWindow
    visible: true
    width: 1920
    height: 1080
    minimumWidth: 1280
    minimumHeight: 720
    title: "FK-2000 SKK — Söweş Dolandyryş Kompleksi"
    color: "#040810"

    Rectangle {
        anchors.fill: parent
        color: "#040810"

        Rectangle {
            anchors.fill: parent
            anchors.margins: -1
            color: "transparent"
            border.width: 1
            border.color: "#00D4FF"
            opacity: 0.15
        }
    }

    property var radarTargets: []

    Connections {
        target: backend
        function onTargetsJsonChanged(jsonStr) {
            try {
                radarTargets = JSON.parse(jsonStr);
            } catch(e) {}
        }
        function onSystemTimeChanged(t) { topBar.systemTime = t; }
        function onSystemStatusChanged(s) { topBar.systemStatus = s; }
        function onTargetCountChanged(c) { topBar.targetCount = c; }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 0
        spacing: 0

        TopBar {
            id: topBar
            Layout.fillWidth: true
            Layout.preferredHeight: 56
            systemTime: backend.systemTime
            systemStatus: backend.systemStatus
            targetCount: backend.targetCount
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0

            Sidebar {
                id: sidebar
                Layout.preferredWidth: 64
                Layout.fillHeight: true
            }

            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 0

                RadarView {
                    id: radarView
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    sweepAngle: backend ? backend.sweepAngle : 0
                    targets: mainWindow.radarTargets
                }

                Rectangle {
                    Layout.preferredWidth: 320
                    Layout.fillHeight: true
                    color: "#080C14"

                    Rectangle {
                        anchors.left: parent.left
                        width: 1
                        height: parent.height
                        color: "#00D4FF"
                        opacity: 0.15
                    }

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 0
                        spacing: 0

                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 36
                            color: "#0A1628"

                            Rectangle {
                                anchors.bottom: parent.bottom
                                width: parent.width
                                height: 1
                                color: "#0A3D5C"
                            }

                            Text {
                                anchors.centerIn: parent
                                text: "NYŞAN MAGLUMATLARY"
                                color: "#4A90D9"
                                font.pixelSize: 11
                                font.bold: true
                                font.family: "Segoe UI"
                                font.letterSpacing: 1
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 160
                            color: "#0A1018"

                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 12
                                spacing: 8

                                Text {
                                    text: "Saýlanan nyşan ýok"
                                    color: "#4A6A8A"
                                    font.pixelSize: 10
                                    font.family: "Segoe UI"
                                    Layout.alignment: Qt.AlignHCenter
                                }

                                Rectangle {
                                    Layout.fillWidth: true
                                    height: 1
                                    color: "#0A3D5C"
                                    opacity: 0.5
                                }

                                GridLayout {
                                    columns: 2
                                    columnSpacing: 8
                                    rowSpacing: 4
                                    Layout.fillWidth: true

                                    Text { text: "Umumy nyşan:"; color: "#4A6A8A"; font.pixelSize: 10; font.family: "Segoe UI" }
                                    Text { text: backend.targetCount; color: "#FFD54F"; font.pixelSize: 10; font.family: "Consolas"; font.bold: true }

                                    Text { text: "Radar aralygy:"; color: "#4A6A8A"; font.pixelSize: 10; font.family: "Segoe UI" }
                                    Text { text: "45 km"; color: "#90CAF9"; font.pixelSize: 10; font.family: "Consolas"; font.bold: true }

                                    Text { text: "Söweş düzgüni:"; color: "#4A6A8A"; font.pixelSize: 10; font.family: "Segoe UI" }
                                    Text { text: "AWTOMATIK"; color: backend.systemStatus === "ONLINE" ? "#00E676" : "#FF9100"; font.pixelSize: 10; font.family: "Consolas"; font.bold: true }

                                    Text { text: "Ulgam wagty:"; color: "#4A6A8A"; font.pixelSize: 10; font.family: "Segoe UI" }
                                    Text { text: backend.systemTime; color: "#4FC3F7"; font.pixelSize: 10; font.family: "Consolas" }
                                }
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 100
                            color: "#080C14"

                            Flow {
                                anchors.fill: parent
                                anchors.margins: 8
                                spacing: 6

                                Repeater {
                                    model: [
                                        { text: "NYŞAN GOŞ", color: "#00D4FF" },
                                        { text: "HEMLÄ ÇAGYR", color: "#FF9100" },
                                        { text: "AWTO GÖZLEG", color: "#00E676" },
                                        { text: "RADAR DURUZ", color: "#FF1744" },
                                    ]
                                    delegate: Rectangle {
                                        width: 140
                                        height: 32
                                        color: "#0A1628"
                                        radius: 4
                                        border.width: 1
                                        border.color: model.modelData.color
                                        opacity: 0.8

                                        Text {
                                            anchors.centerIn: parent
                                            text: model.modelData.text
                                            color: model.modelData.color
                                            font.pixelSize: 10
                                            font.family: "Segoe UI"
                                            font.bold: true
                                        }

                                        MouseArea {
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            onEntered: parent.opacity = 1.0
                                            onExited: parent.opacity = 0.8
                                            onClicked: {
                                                if (index === 0) backend.add_target_at(
                                                    Math.random() * 20000 - 10000,
                                                    Math.random() * 20000 - 10000
                                                );
                                                if (index === 3) backend.toggle_pause();
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 100
                            color: "#0A1018"

                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 12
                                spacing: 6

                                Text { text: "HOWP DEREJELERI"; color: "#4A90D9"; font.pixelSize: 10; font.bold: true; font.family: "Segoe UI"; font.letterSpacing: 1 }

                                Repeater {
                                    model: [
                                        { label: "CRITICAL", color: "#FF1744" },
                                        { label: "HIGH", color: "#FF9100" },
                                        { label: "MEDIUM", color: "#FFEA00" },
                                        { label: "LOW", color: "#00E676" },
                                        { label: "FRIENDLY", color: "#448AFF" },
                                    ]
                                    delegate: RowLayout {
                                        Layout.fillWidth: true
                                        spacing: 8
                                        Rectangle {
                                            width: 10; height: 10; radius: 5
                                            color: model.modelData.color
                                        }
                                        Text { text: model.modelData.label; color: "#B0B0B0"; font.pixelSize: 10; font.family: "Consolas" }
                                    }
                                }
                            }
                        }

                        Item { Layout.fillHeight: true }
                    }
                }
            }
        }

        TargetTable {
            id: targetTable
            Layout.fillWidth: true
            Layout.preferredHeight: 170
            targetModel: backend.get_target_model()
        }
    }
}
