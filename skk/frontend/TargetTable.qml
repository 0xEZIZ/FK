import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: targetTable
    color: "#080C14"

    property var targetModel: null

    Rectangle {
        anchors.bottom: parent.top
        width: parent.width
        height: 1
        color: "#00D4FF"
        opacity: 0.2
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 0

        // Header
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 32
            color: "#0A1628"

            Rectangle {
                anchors.bottom: parent.bottom
                width: parent.width
                height: 1
                color: "#0A3D5C"
            }

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 8
                anchors.rightMargin: 8
                spacing: 4

                Text { text: "ID"; color: "#4A90D9"; font.pixelSize: 10; font.bold: true; font.family: "Consolas"; Layout.preferredWidth: 30 }
                Text { text: "Type"; color: "#4A90D9"; font.pixelSize: 10; font.bold: true; font.family: "Consolas"; Layout.preferredWidth: 80 }
                Text { text: "Speed"; color: "#4A90D9"; font.pixelSize: 10; font.bold: true; font.family: "Consolas"; Layout.preferredWidth: 55; horizontalAlignment: Text.AlignRight }
                Text { text: "Alt"; color: "#4A90D9"; font.pixelSize: 10; font.bold: true; font.family: "Consolas"; Layout.preferredWidth: 55; horizontalAlignment: Text.AlignRight }
                Text { text: "Azim"; color: "#4A90D9"; font.pixelSize: 10; font.bold: true; font.family: "Consolas"; Layout.preferredWidth: 50; horizontalAlignment: Text.AlignRight }
                Text { text: "Dist"; color: "#4A90D9"; font.pixelSize: 10; font.bold: true; font.family: "Consolas"; Layout.preferredWidth: 55; horizontalAlignment: Text.AlignRight }
                Text { text: "Threat"; color: "#4A90D9"; font.pixelSize: 10; font.bold: true; font.family: "Consolas"; Layout.preferredWidth: 50 }
                Text { text: "Status"; color: "#4A90D9"; font.pixelSize: 10; font.bold: true; font.family: "Consolas"; Layout.preferredWidth: 60 }
            }
        }

        // Data rows
        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            interactive: true
            model: targetModel

            delegate: Rectangle {
                width: parent ? parent.width : 0
                height: 24
                color: index % 2 === 0 ? "#080C14" : "#0A1018"

                Rectangle {
                    anchors.bottom: parent.bottom
                    width: parent.width
                    height: 1
                    color: "#0A1628"
                }

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 8
                    anchors.rightMargin: 8
                    spacing: 4

                    Text {
                        text: model.targetId || ""
                        color: "#E0E0E0"
                        font.pixelSize: 10
                        font.family: "Consolas"
                        Layout.preferredWidth: 30
                    }
                    Text {
                        text: model.targetType || ""
                        color: "#B0B0B0"
                        font.pixelSize: 10
                        font.family: "Segoe UI"
                        Layout.preferredWidth: 80
                        elide: Text.ElideRight
                    }
                    Text {
                        text: model.speed !== undefined ? Number(model.speed).toFixed(0) + " m/s" : ""
                        color: "#90CAF9"
                        font.pixelSize: 10
                        font.family: "Consolas"
                        Layout.preferredWidth: 55
                        horizontalAlignment: Text.AlignRight
                    }
                    Text {
                        text: model.altitude !== undefined ? Number(model.altitude).toFixed(0) + "m" : ""
                        color: "#90CAF9"
                        font.pixelSize: 10
                        font.family: "Consolas"
                        Layout.preferredWidth: 55
                        horizontalAlignment: Text.AlignRight
                    }
                    Text {
                        text: model.azimuth !== undefined ? Number(model.azimuth).toFixed(1) + "°" : ""
                        color: "#90CAF9"
                        font.pixelSize: 10
                        font.family: "Consolas"
                        Layout.preferredWidth: 50
                        horizontalAlignment: Text.AlignRight
                    }
                    Text {
                        text: model.distance !== undefined ? (Number(model.distance) / 1000).toFixed(1) + "km" : ""
                        color: "#90CAF9"
                        font.pixelSize: 10
                        font.family: "Consolas"
                        Layout.preferredWidth: 55
                        horizontalAlignment: Text.AlignRight
                    }
                    Rectangle {
                        Layout.preferredWidth: 50
                        Layout.fillHeight: true
                        color: "transparent"

                        Rectangle {
                            anchors.centerIn: parent
                            width: threatLabel.width + 12
                            height: 16
                            radius: 2
                            color: {
                                var t = model.threat || "";
                                if (t === "critical") return "#FF1744";
                                if (t === "high") return "#FF9100";
                                if (t === "medium") return "#FFEA00";
                                return "#00E676";
                            }
                            opacity: 0.2

                            Text {
                                id: threatLabel
                                anchors.centerIn: parent
                                text: {
                                    var t = model.threat || "";
                                    if (t === "critical") return "CRIT";
                                    if (t === "high") return "HIGH";
                                    if (t === "medium") return "MED";
                                    return "LOW";
                                }
                                color: {
                                    var t = model.threat || "";
                                    if (t === "critical") return "#FF1744";
                                    if (t === "high") return "#FF9100";
                                    if (t === "medium") return "#FFEA00";
                                    return "#00E676";
                                }
                                font.pixelSize: 9
                                font.bold: true
                                font.family: "Consolas"
                            }
                        }
                    }
                    Text {
                        text: {
                            var s = model.status || "none";
                            if (s === "tracking") return "▶ TRACK";
                            if (s === "engaged") return "⚔ ENGAGE";
                            if (s === "destroyed") return "✕ DESTR";
                            return "○ IDLE";
                        }
                        color: {
                            var s = model.status || "none";
                            if (s === "destroyed") return "#666";
                            if (s === "engaged") return "#FF9100";
                            return "#4A90D9";
                        }
                        font.pixelSize: 9
                        font.family: "Consolas"
                        font.bold: true
                        Layout.preferredWidth: 60
                    }
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    onEntered: parent.color = "#0A2030"
                    onExited: parent.color = index % 2 === 0 ? "#080C14" : "#0A1018"
                    onClicked: {
                        if (model.targetId !== undefined) {
                            backend.remove_target(model.targetId);
                        }
                    }
                }
            }

            ScrollBar.vertical: ScrollBar {
                active: true
                policy: ScrollBar.AsNeeded
                contentItem: Rectangle {
                    color: "#0A3D5C"
                    radius: 2
                }
                background: Rectangle { color: "#080C14" }
            }
        }
    }
}
