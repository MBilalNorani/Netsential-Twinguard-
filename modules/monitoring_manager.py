
from PySide6.QtCore import QObject, QThread, QTimer, Signal

from modules.lan_discovery import discover_devices


class ScanWorker(QThread):
    """Run LAN discovery in a separate thread."""

    scan_completed = Signal(dict)
    scan_failed = Signal(str)

    def run(self):
        try:
            result = discover_devices(timeout=5)

            if result.get("success"):
                self.scan_completed.emit(result)
            else:
                self.scan_failed.emit(
                    result.get("error", "LAN discovery failed.")
                )

        except Exception as error:
            self.scan_failed.emit(str(error))


class MonitoringManager(QObject):
    """Schedule automatic LAN discovery without freezing the GUI."""

    scan_completed = Signal(dict)
    scan_failed = Signal(str)
    monitoring_status_changed = Signal(bool)

    def __init__(self, interval=30000, parent=None):
        super().__init__(parent)

        self.interval = interval
        self.timer = QTimer(self)
        self.timer.setInterval(self.interval)

        self.worker = None
        self.monitoring_active = False

        self.timer.timeout.connect(self.start_scan)

    def start_monitoring(self):
        if self.monitoring_active:
            return

        self.monitoring_active = True
        self.monitoring_status_changed.emit(True)

        # Start the first scan immediately.
        self.start_scan()

        # Schedule subsequent scans.
        self.timer.start()

    def pause_monitoring(self):
        if not self.monitoring_active:
            return

        self.monitoring_active = False
        self.timer.stop()

        self.monitoring_status_changed.emit(False)

    def start_scan(self):
        # Prevent overlapping scans.
        if self.worker is not None and self.worker.isRunning():
            return

        self.worker = ScanWorker(self)

        self.worker.scan_completed.connect(
            self.scan_completed.emit
        )

        self.worker.scan_failed.connect(
            self.scan_failed.emit
        )

        self.worker.start()

    def stop_monitoring(self):
        self.pause_monitoring()

        # An active scan is allowed to finish safely.
        if self.worker is not None and self.worker.isRunning():
            self.worker.wait()
