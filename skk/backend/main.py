"""
FK-2000 SKK (Söweş Dolandyryş Kompleksi)
PySide6 + QML Command & Control Interface

Asyl SKK.jpg interfeýsinden esinlenip döredildi.
"""

import sys
import os
import math
import random
import time
import json
from typing import Optional
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import (
    QObject, Signal, Slot, QTimer, QUrl, QPropertyAnimation,
    QEasingCurve, Qt, QAbstractListModel, QModelIndex,
    Property, QRectF, QPointF
)
from PySide6.QtGui import QGuiApplication, QFont
from PySide6.QtQml import QQmlApplicationEngine

from target_manager import TargetManager, Target, ThreatLevel, EngagementStatus
from radar_engine import RadarEngine, RadarConfig


class TargetTableModel(QAbstractListModel):
    Roles = {
        Qt.UserRole + 1: b"targetId",
        Qt.UserRole + 2: b"targetType",
        Qt.UserRole + 3: b"speed",
        Qt.UserRole + 4: b"altitude",
        Qt.UserRole + 5: b"azimuth",
        Qt.UserRole + 6: b"distance",
        Qt.UserRole + 7: b"threat",
        Qt.UserRole + 8: b"status",
        Qt.UserRole + 9: b"color",
        Qt.UserRole + 10: b"posX",
        Qt.UserRole + 11: b"posY",
        Qt.UserRole + 12: b"heading",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._targets: list[dict] = []

    def rowCount(self, parent=QModelIndex()):
        return len(self._targets)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or index.row() >= len(self._targets):
            return None
        t = self._targets[index.row()]
        role_map = {
            Qt.UserRole + 1: t["id"],
            Qt.UserRole + 2: t["type"],
            Qt.UserRole + 3: t["speed"],
            Qt.UserRole + 4: t["altitude"],
            Qt.UserRole + 5: t["azimuth"],
            Qt.UserRole + 6: t["distance"],
            Qt.UserRole + 7: t["threat"],
            Qt.UserRole + 8: t["status"],
            Qt.UserRole + 9: t.get("color", "#00E676"),
            Qt.UserRole + 10: t.get("x", 0),
            Qt.UserRole + 11: t.get("y", 0),
            Qt.UserRole + 12: t.get("heading", 0),
        }
        return role_map.get(role, None)

    def roleNames(self):
        return self.Roles

    def update_targets(self, targets: list[dict]):
        self.beginResetModel()
        self._targets = targets
        self.endResetModel()


class BackendBridge(QObject):
    sweepAngleChanged = Signal(float)
    targetsChanged = Signal()
    targetAdded = Signal(int)
    targetRemoved = Signal(int)
    systemTimeChanged = Signal(str)
    systemStatusChanged = Signal(str)
    targetCountChanged = Signal(int)
    targetListChanged = Signal()
    targetsJsonChanged = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._target_manager = TargetManager()
        self._radar_engine = RadarEngine(RadarConfig(
            range_km=45.0,
            range_rings=6,
            sweep_speed_rpm=15.0,
        ))
        self._target_model = TargetTableModel()
        self._sweep_angle = 0.0
        self._system_status = "ONLINE"
        self._target_count = 0
        self._running = False
        self._timer = QTimer()
        self._timer.timeout.connect(self._tick)
        self._timer.setInterval(33)

        self._spawn_timer = QTimer()
        self._spawn_timer.timeout.connect(self._spawn_target)
        self._spawn_timer.setInterval(2000)

    def _tick(self):
        self._sweep_angle = self._radar_engine.update()
        self.sweepAngleChanged.emit(self._sweep_angle)

        self._target_manager.update(0.033)

        targets = self._target_manager.get_targets()
        target_dicts = []
        for t in targets:
            d = t.to_dict()
            d["color"] = self._get_threat_color(t.threat)
            d["x"] = t.x
            d["y"] = t.y
            d["heading"] = t.heading
            target_dicts.append(d)

        self._target_model.update_targets(target_dicts)
        self.targetsJsonChanged.emit(json.dumps(target_dicts))

        new_count = len(targets)
        if new_count != self._target_count:
            self._target_count = new_count
            self.targetCountChanged.emit(new_count)

        now = datetime.now()
        self.systemTimeChanged.emit(now.strftime("%Y-%m-%d  %H:%M:%S"))

    def _spawn_target(self):
        if not self._running:
            return
        if self._target_manager.get_target_count() < 25:
            target = self._target_manager.add_random_target()
            self.targetAdded.emit(target.id)

    @Slot()
    def start(self):
        self._running = True
        self._timer.start()
        self._spawn_timer.start()

    @Slot()
    def stop(self):
        self._running = False
        self._timer.stop()
        self._spawn_timer.stop()

    @Slot()
    def clear_targets(self):
        self._target_manager.clear()
        self._target_model.update_targets([])
        self._target_count = 0
        self.targetCountChanged.emit(0)

    @Slot(int)
    def remove_target(self, target_id: int):
        self._target_manager.remove_target(target_id)

    @Slot()
    def toggle_pause(self):
        if self._running:
            self.stop()
            self._system_status = "PAUSED"
        else:
            self.start()
            self._system_status = "ONLINE"
        self.systemStatusChanged.emit(self._system_status)

    @Slot(result=str)
    def get_system_time(self) -> str:
        return datetime.now().strftime("%Y-%m-%d  %H:%M:%S")

    @Slot(float, float, result=int)
    def add_target_at(self, x: float, y: float) -> int:
        from target_manager import Target, ThreatLevel, EngagementStatus, TargetType
        distance = math.sqrt(x**2 + y**2)
        azimuth = math.degrees(math.atan2(x, y)) % 360
        target = Target(
            id=self._target_manager._next_id,
            target_type=TargetType.UNKNOWN,
            x=x, y=y,
            speed=random.uniform(100, 500),
            altitude=random.uniform(500, 8000),
            azimuth=azimuth,
            distance=distance,
            heading=random.uniform(0, 360),
            threat=ThreatLevel.HIGH,
        )
        self._target_manager._targets[target.id] = target
        self._target_manager._next_id += 1
        self.targetAdded.emit(target.id)
        return target.id

    @staticmethod
    def _get_threat_color(threat: ThreatLevel) -> str:
        colors = {
            ThreatLevel.CRITICAL: "#FF1744",
            ThreatLevel.HIGH: "#FF9100",
            ThreatLevel.MEDIUM: "#FFEA00",
            ThreatLevel.LOW: "#00E676",
        }
        return colors.get(threat, "#00E676")

    @Slot(result=QObject)
    def get_target_model(self) -> QObject:
        return self._target_model

    @Property(float, notify=sweepAngleChanged)
    def sweepAngle(self):
        return self._sweep_angle

    @Property(str, notify=systemTimeChanged)
    def systemTime(self):
        return datetime.now().strftime("%Y-%m-%d  %H:%M:%S")

    @Property(str, notify=systemStatusChanged)
    def systemStatus(self):
        return self._system_status

    @Property(int, notify=targetCountChanged)
    def targetCount(self):
        return self._target_count


def main():
    app = QGuiApplication(sys.argv)
    app.setApplicationName("FK-2000 SKK")

    font = QFont("Segoe UI", 10)
    app.setFont(font)

    engine = QQmlApplicationEngine()
    bridge = BackendBridge()

    context = engine.rootContext()
    context.setContextProperty("backend", bridge)

    qml_path = Path(__file__).parent.parent / "frontend" / "Main.qml"
    engine.load(QUrl.fromLocalFile(str(qml_path)))

    if not engine.rootObjects():
        print("ERROR: QML faýl ýüklenip bilinmedi!")
        sys.exit(-1)

    bridge.start()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
