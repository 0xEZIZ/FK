import QtQuick 2.15
import QtQuick.Shapes 1.15

Item {
    id: radarView

    property double sweepAngle: 0.0
    property var targets: []

    Rectangle {
        anchors.fill: parent
        color: "#000B14"
    }

    Canvas {
        id: radarCanvas
        anchors.fill: parent
        antialiasing: true

        readonly property real centerX: width / 2
        readonly property real centerY: height / 2
        readonly property real maxRadius: Math.min(width, height) * 0.42

        onPaint: {
            var ctx = getContext("2d");
            var cx = centerX;
            var cy = centerY;
            var R = maxRadius;

            ctx.reset();

            // Background
            ctx.fillStyle = "#000B14";
            ctx.fillRect(0, 0, width, height);

            // Outer glow
            var gradient = ctx.createRadialGradient(cx, cy, R - 2, cx, cy, R + 20);
            gradient.addColorStop(0, "rgba(0, 180, 255, 0)");
            gradient.addColorStop(0.5, "rgba(0, 180, 255, 0.05)");
            gradient.addColorStop(1, "rgba(0, 180, 255, 0)");
            ctx.fillStyle = gradient;
            ctx.fillRect(0, 0, width, height);

            // === RANGE RINGS ===
            var ringCount = 6;
            var ringColors = ["#061E30", "#072438", "#082A40", "#083048", "#093650", "#0A3C58"];
            for (var i = 0; i < ringCount; i++) {
                var r = R * (i + 1) / ringCount;
                ctx.beginPath();
                ctx.arc(cx, cy, r, 0, Math.PI * 2);
                ctx.strokeStyle = ringColors[i % ringColors.length];
                ctx.lineWidth = 1;
                ctx.stroke();

                // Range labels
                var km = Math.round(45 * (i + 1) / ringCount);
                ctx.fillStyle = "#0A5C8C";
                ctx.font = "9px Consolas";
                ctx.textAlign = "left";
                ctx.fillText(km + " km", cx + r + 4, cy + 4);
            }

            // === AZIMUTH MARKINGS ===
            ctx.strokeStyle = "#082A40";
            ctx.lineWidth = 1;
            for (var deg = 0; deg < 360; deg += 10) {
                var rad = deg * Math.PI / 180;
                if (deg % 30 === 0) {
                    ctx.lineWidth = 1.5;
                    ctx.strokeStyle = "#0A3D5C";
                } else {
                    ctx.lineWidth = 0.5;
                    ctx.strokeStyle = "#082138";
                }
                ctx.beginPath();
                ctx.moveTo(cx + Math.cos(rad - Math.PI/2) * R * 0.97, cy + Math.sin(rad - Math.PI/2) * R * 0.97);
                ctx.lineTo(cx + Math.cos(rad - Math.PI/2) * R, cy + Math.sin(rad - Math.PI/2) * R);
                ctx.stroke();
            }

            // Azimuth numbers
            var azimuths = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330];
            var labels = ["0°", "30°", "60°", "90°", "120°", "150°", "180°", "210°", "240°", "270°", "300°", "330°"];
            ctx.fillStyle = "#0A5C8C";
            ctx.font = "10px Consolas";
            ctx.textAlign = "center";
            for (var a = 0; a < azimuths.length; a++) {
                var ang = (azimuths[a] - 90) * Math.PI / 180;
                var tx = cx + Math.cos(ang) * (R + 14);
                var ty = cy + Math.sin(ang) * (R + 14);
                ctx.fillText(labels[a], tx, ty + 3);
            }

            // Cardinal directions
            ctx.fillStyle = "#00B4FF";
            ctx.font = "bold 13px Segoe UI";
            var cardinals = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];
            var cardAngles = [0, 45, 90, 135, 180, 225, 270, 315];
            for (var c = 0; c < cardinals.length; c++) {
                var ca = (cardAngles[c] - 90) * Math.PI / 180;
                var ctx2 = cx + Math.cos(ca) * (R + 28);
                var cty = cy + Math.sin(ca) * (R + 28);
                ctx.fillText(cardinals[c], ctx2, cty + 4);
            }

            // === CROSSHAIR ===
            ctx.strokeStyle = "#0A3D5C";
            ctx.lineWidth = 0.5;
            ctx.beginPath();
            ctx.moveTo(cx - R * 0.95, cy);
            ctx.lineTo(cx + R * 0.95, cy);
            ctx.stroke();
            ctx.beginPath();
            ctx.moveTo(cx, cy - R * 0.95);
            ctx.lineTo(cx, cy + R * 0.95);
            ctx.stroke();

            // Center crosshair
            ctx.strokeStyle = "#00D4FF";
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.moveTo(cx - 12, cy);
            ctx.lineTo(cx - 4, cy);
            ctx.stroke();
            ctx.beginPath();
            ctx.moveTo(cx + 4, cy);
            ctx.lineTo(cx + 12, cy);
            ctx.stroke();
            ctx.beginPath();
            ctx.moveTo(cx, cy - 12);
            ctx.lineTo(cx, cy - 4);
            ctx.stroke();
            ctx.beginPath();
            ctx.moveTo(cx, cy + 4);
            ctx.lineTo(cx, cy + 12);
            ctx.stroke();

            // Center dot
            ctx.fillStyle = "#00D4FF";
            ctx.beginPath();
            ctx.arc(cx, cy, 2, 0, Math.PI * 2);
            ctx.fill();

            // FK-2000 position marker at center
            ctx.fillStyle = "#00D4FF";
            ctx.font = "bold 8px Consolas";
            ctx.textAlign = "center";
            ctx.fillText("FK-2000", cx, cy + 22);

            // === SWEEP LINE (rotating) ===
            var sweepRad = (sweepAngle - 90) * Math.PI / 180;

            // Sweep glow (gradient wedge)
            var sweepGrad = ctx.createConicGradient ? null : null;
            try {
                ctx.save();
                ctx.beginPath();
                ctx.moveTo(cx, cy);
                ctx.arc(cx, cy, R, sweepRad - 1.2, sweepRad);
                ctx.closePath();

                var grd = ctx.createRadialGradient(cx, cy, 0, cx, cy, R);
                grd.addColorStop(0, "rgba(0, 212, 255, 0.08)");
                grd.addColorStop(0.5, "rgba(0, 212, 255, 0.03)");
                grd.addColorStop(1, "rgba(0, 212, 255, 0.0)");
                ctx.fillStyle = grd;
                ctx.fill();
                ctx.restore();
            } catch(e) {}

            // Sweep line
            ctx.strokeStyle = "rgba(0, 212, 255, 0.7)";
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.moveTo(cx, cy);
            ctx.lineTo(cx + Math.cos(sweepRad) * R, cy + Math.sin(sweepRad) * R);
            ctx.stroke();

            // Sweep tip glow
            var tipX = cx + Math.cos(sweepRad) * R;
            var tipY = cy + Math.sin(sweepRad) * R;
            var tipGrad = ctx.createRadialGradient(tipX, tipY, 0, tipX, tipY, 15);
            tipGrad.addColorStop(0, "rgba(0, 212, 255, 0.4)");
            tipGrad.addColorStop(1, "rgba(0, 212, 255, 0)");
            ctx.fillStyle = tipGrad;
            ctx.beginPath();
            ctx.arc(tipX, tipY, 15, 0, Math.PI * 2);
            ctx.fill();

            // === TARGETS ===
            var maxRange = 45000;
            var scale = R / maxRange;
            var threatColors = {
                "critical": "#FF1744",
                "high": "#FF9100",
                "medium": "#FFEA00",
                "low": "#00E676"
            };

            for (var ti = 0; ti < targets.length; ti++) {
                var t = targets[ti];
                if (!t || t.status === "destroyed") continue;

                var tx = cx + t.x * scale;
                var ty = cy - t.y * scale;

                if (tx < 0 || tx > width || ty < 0 || ty > height) continue;

                var threat = t.threat || "low";
                var color = threatColors[threat] || "#00E676";

                // Target blip
                var blipSize = 6 + (threat === "critical" ? 4 : threat === "high" ? 2 : 0);

                // Glow
                var gGrad = ctx.createRadialGradient(tx, ty, 0, tx, ty, blipSize * 3);
                gGrad.addColorStop(0, color + "40");
                gGrad.addColorStop(1, "rgba(0,0,0,0)");
                ctx.fillStyle = gGrad;
                ctx.beginPath();
                ctx.arc(tx, ty, blipSize * 3, 0, Math.PI * 2);
                ctx.fill();

                // Blip
                ctx.fillStyle = color;
                ctx.beginPath();
                ctx.arc(tx, ty, blipSize, 0, Math.PI * 2);
                ctx.fill();

                // Blip border
                ctx.strokeStyle = "#FFFFFF";
                ctx.lineWidth = 1;
                ctx.beginPath();
                ctx.arc(tx, ty, blipSize, 0, Math.PI * 2);
                ctx.stroke();

                // Target label
                ctx.fillStyle = "#E0E0E0";
                ctx.font = "9px Consolas";
                ctx.textAlign = "left";
                ctx.fillText("T-" + t.id, tx + blipSize + 4, ty + 3);

                // Target heading vector (short line showing direction)
                if (t.heading !== undefined) {
                    var hRad = (t.heading - 90) * Math.PI / 180;
                    ctx.strokeStyle = color;
                    ctx.lineWidth = 1;
                    ctx.beginPath();
                    ctx.moveTo(tx, ty);
                    ctx.lineTo(tx + Math.cos(hRad) * 20, ty + Math.sin(hRad) * 20);
                    ctx.stroke();
                }
            }
        }

        Connections {
            target: backend
            function onSweepAngleChanged(angle) {
                sweepAngle = angle;
                radarCanvas.requestPaint();
            }
            function onTargetsChanged() {
                radarCanvas.requestPaint();
            }
        }
    }

    Timer {
        interval: 100
        running: true
        repeat: true
        onTriggered: radarCanvas.requestPaint()
    }
}
