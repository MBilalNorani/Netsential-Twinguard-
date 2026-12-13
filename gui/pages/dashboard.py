
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget,
    QSizePolicy , QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from modules.lan_discovery import discover_devices
from modules.device_store import save_devices, get_saved_devices
from modules.digital_twin import DigitalTwin
from modules.monitoring_manager import MonitoringManager
from gui.components.topology_view import TopologyView


class DashboardWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()

        self.user = user
        self.setWindowTitle("NetSentinel TwinGuard")
        self.setMinimumSize(1050, 700)
        self.resize(1200, 760)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #0B1220;
                color: #E5E7EB;
                font-family: Segoe UI, Arial;
            }

            QFrame#Sidebar {
                background-color: #111C2D;
                border-right: 1px solid #243247;
            }

            QLabel#Brand {
                color: #34D399;
                font-size: 23px;
                font-weight: bold;
            }

            QLabel#Subtitle {
                color: #94A3B8;
                font-size: 11px;
            }

            QPushButton#NavButton {
                background-color: transparent;
                color: #CBD5E1;
                border: none;
                border-radius: 8px;
                padding: 13px;
                text-align: left;
                font-size: 13px;
            }

            QPushButton#NavButton:hover,
            QPushButton#NavButton:checked {
                background-color: #1D3440;
                color: #34D399;
            }

            QFrame#Panel {
                background-color: #111C2D;
                border: 1px solid #26364C;
                border-radius: 12px;
            }

            QLabel#CardTitle {
                color: #94A3B8;
                font-size: 12px;
            }

            QLabel#CardValue {
                color: #34D399;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#PageTitle {
                font-size: 25px;
                font-weight: bold;
                color: #F8FAFC;
            }

            QLabel#Muted {
                color: #94A3B8;
                font-size: 12px;
            }

            QPushButton#ActionButton {
                background-color: #059669;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 20px;
                font-weight: bold;
            }

            QPushButton#ActionButton:hover {
                background-color: #10B981;
            }
        """)

        self.build_ui()

    def build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(235)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 25, 16, 20)
        sidebar_layout.setSpacing(8)

        brand = QLabel("NetSentinel")
        brand.setObjectName("Brand")

        subtitle = QLabel("TWINGUARD SECURITY")
        subtitle.setObjectName("Subtitle")

        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(30)

        self.stack = QStackedWidget()
        self.nav_buttons = []

        pages = [
            ("⌂   Overview", self.create_overview),
            ("⌕   LAN Discovery", self.create_lan_discovery),
            ("◇   Digital Twin", self.create_digital_twin),
            ("⌘   Network Topology", self.create_network_topology),            
            ("⬡   Firewall Lab", self.create_placeholder),
            ("◉   Threat Monitor", self.create_placeholder),
            ("▤   Logs & Reports", self.create_placeholder),
            ("⚙   Settings", self.create_placeholder),
        ]

        for index, (name, page_function) in enumerate(pages):
            button = QPushButton(name)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed
            )
            button.clicked.connect(
                lambda checked=False, i=index: self.change_page(i)
            )

            sidebar_layout.addWidget(button)
            self.nav_buttons.append(button)

            page = page_function() if index < 3 else page_function(name)

            self.stack.addWidget(page)

        sidebar_layout.addStretch()

        user_label = QLabel(
            f"Logged in as\n{self.user.get('username', 'User')}"
        )
        user_label.setObjectName("Muted")
        sidebar_layout.addWidget(user_label)

        # Main content
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 28, 30, 25)

        content_layout.addWidget(self.stack)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content, 1)

        self.change_page(0)

    def create_overview(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(22)

        heading = QLabel("Security Overview")
        heading.setObjectName("PageTitle")

        welcome = QLabel(
            f"Welcome back, {self.user.get('username', 'User')}. "
            "Manage your network's digital twin from here."
        )
        welcome.setObjectName("Muted")

        layout.addWidget(heading)
        layout.addWidget(welcome)

        # Status cards
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        cards = [
            ("LAN DEVICES", "Not scanned"),
            ("DIGITAL TWIN", "Not created"),
            ("FIREWALL RULES", "0"),
            ("THREATS", "0 detected"),
        ]

        for title, value in cards:
            card = QFrame()
            card.setObjectName("Panel")

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(18, 18, 18, 18)

            title_label = QLabel(title)
            title_label.setObjectName("CardTitle")

            value_label = QLabel(value)
            value_label.setObjectName("CardValue")

            if title == "LAN DEVICES":
                self.device_count_value = value_label
            elif title == "DIGITAL TWIN":
                self.twin_card_value = value_label

            card_layout.addWidget(title_label)
            card_layout.addWidget(value_label)

            cards_layout.addWidget(card)

        layout.addLayout(cards_layout)

        # Digital Twin panel
        twin_panel = QFrame()
        twin_panel.setObjectName("Panel")

        twin_layout = QVBoxLayout(twin_panel)
        twin_layout.setContentsMargins(24, 24, 24, 24)
        twin_layout.setSpacing(14)

        twin_title = QLabel("Your Network Digital Twin")
        twin_title.setObjectName("PageTitle")

        twin_description = QLabel(
            "NetSentinel TwinGuard will discover your real LAN, "
            "create a virtual copy, and let you test security "
            "changes safely before applying approved rules."
        )
        twin_description.setObjectName("Muted")
        twin_description.setWordWrap(True)

        self.twin_overview_status = QLabel(
            "●  Digital Twin Engine: Not created"
        )
        self.twin_overview_status.setStyleSheet(
            "color: #FBBF24; font-size: 13px;"
        )

        twin_layout.addWidget(twin_title)
        twin_layout.addWidget(twin_description)
        twin_layout.addSpacing(10)
        twin_layout.addWidget(self.twin_overview_status)

        layout.addWidget(twin_panel)

        # Quick actions
        action_title = QLabel("Quick Actions")
        action_title.setObjectName("PageTitle")
        layout.addWidget(action_title)

        actions_layout = QHBoxLayout()

        discover_button = QPushButton("Start LAN Discovery")
        discover_button.setObjectName("ActionButton")
        discover_button.clicked.connect(
            lambda: self.change_page(1)
        )

        twin_button = QPushButton("Open Digital Twin")
        twin_button.setObjectName("ActionButton")
        twin_button.clicked.connect(
            lambda: self.change_page(2)
        )

        actions_layout.addWidget(discover_button)
        actions_layout.addWidget(twin_button)
        actions_layout.addStretch()

        layout.addLayout(actions_layout)
        layout.addStretch()

        return page
    
    def create_lan_discovery(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(18)

        title = QLabel("LAN Discovery")
        title.setObjectName("PageTitle")

        description = QLabel(
            "Discover devices connected to your local network "
            "and maintain a record in the NetSentinel database."
        )
        description.setObjectName("Muted")
        description.setWordWrap(True)

        self.network_status = QLabel("Network scan not started.")
        self.network_status.setObjectName("Muted")

        self.monitoring_status = QLabel("Monitoring: Paused")
        self.monitoring_status.setObjectName("Muted")

        self.scan_button = QPushButton("Scan Now")
        self.scan_button.setObjectName("ActionButton")
        self.scan_button.clicked.connect(self.scan_lan)

        self.start_monitoring_button = QPushButton("Start Monitoring")
        self.start_monitoring_button.setObjectName("ActionButton")
        self.start_monitoring_button.clicked.connect(
            self.start_lan_monitoring
        )

        self.pause_monitoring_button = QPushButton("Pause Monitoring")
        self.pause_monitoring_button.setObjectName("ActionButton")
        self.pause_monitoring_button.setEnabled(False)
        self.pause_monitoring_button.clicked.connect(
            self.pause_lan_monitoring
        )

        self.device_count_label = QLabel("Saved devices: 0")
        self.device_count_label.setObjectName("Muted")

        self.device_table = QTableWidget()
        self.device_table.setColumnCount(6)

        self.device_table.setHorizontalHeaderLabels([
            "IP Address",
            "MAC Address",
            "Hostname",
            "Vendor",
            "Discovery Source",
            "Status"
        ])

        self.device_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.device_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.device_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        # Background monitoring manager
        self.monitoring_manager = MonitoringManager(
            interval=30000,
            parent=self
        )

        self.monitoring_manager.scan_completed.connect(
            self.handle_monitoring_scan
        )

        self.monitoring_manager.scan_failed.connect(
            self.handle_monitoring_error
        )

        self.monitoring_manager.monitoring_status_changed.connect(
            self.update_monitoring_status
        )

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(self.network_status)
        layout.addWidget(self.monitoring_status)
        layout.addWidget(self.scan_button)
        layout.addWidget(self.start_monitoring_button)
        layout.addWidget(self.pause_monitoring_button)
        layout.addWidget(self.device_count_label)
        layout.addWidget(self.device_table, 1)

        self.load_saved_devices()

        return page

        
    def scan_lan(self):
        self.network_status.setText("Starting manual LAN scan...")
        self.monitoring_manager.start_scan()


    def start_lan_monitoring(self):
        self.monitoring_manager.start_monitoring()


    def pause_lan_monitoring(self):
        self.monitoring_manager.pause_monitoring()


    def update_monitoring_status(self, active):
        if active:
            self.monitoring_status.setText(
                "Monitoring: ACTIVE | Automatic scan every 30 seconds"
            )
            self.start_monitoring_button.setEnabled(False)
            self.pause_monitoring_button.setEnabled(True)
        else:
            self.monitoring_status.setText("Monitoring: Paused")
            self.start_monitoring_button.setEnabled(True)
            self.pause_monitoring_button.setEnabled(False)


    def handle_monitoring_scan(self, result):
        devices = result.get("devices", [])

        if not result.get("network_details"):
            self.network_status.setText(
                "Scan result received, but network details are unavailable."
            )
            return

        save_devices(devices)
        self.load_saved_devices()

        self.device_count_value.setText(str(len([
            device for device in devices
            if device.get("status") == "Online"
        ])))

        network = result["network_details"]["network"]

        self.network_status.setText(
            f"Network: {network} | Latest scan: {len(devices)} devices"
        )


    def handle_monitoring_error(self, error):
        self.network_status.setText(
            f"LAN monitoring error: {error}"
        )

    def create_digital_twin(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(18)

        title = QLabel("Digital Twin Engine")
        title.setObjectName("PageTitle")

        description = QLabel(
            "Create an isolated virtual replica of your discovered LAN "
            "using Mininet."
        )
        description.setObjectName("Muted")
        description.setWordWrap(True)

        self.twin_status = QLabel("Digital Twin: Not created")
        self.twin_status.setObjectName("Muted")

        self.twin_device_count = QLabel("Online devices: 0")
        self.twin_device_count.setObjectName("Muted")

        self.create_twin_button = QPushButton("Create Digital Twin")
        self.create_twin_button.setObjectName("ActionButton")

        self.stop_twin_button = QPushButton("Stop Digital Twin")
        self.stop_twin_button.setEnabled(False)

        self.create_twin_button.clicked.connect(
            self.start_digital_twin
        )

        self.stop_twin_button.clicked.connect(
            self.stop_digital_twin
        )

        self.twin = DigitalTwin()

        self.twin_table = QTableWidget()
        self.twin_table.setColumnCount(4)
        self.twin_table.setHorizontalHeaderLabels([
            "Virtual Host",
            "Virtual IP",
            "Real IP",
            "Hostname"
        ])

        self.twin_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(self.twin_status)
        layout.addWidget(self.twin_device_count)
        layout.addWidget(self.create_twin_button)
        layout.addWidget(self.stop_twin_button)
        layout.addWidget(self.twin_table, 1)

        return page

    def update_twin_status(self, status, device_count=None):
        """
        Keep the Overview card, Overview engine indicator, and Digital
        Twin page in sync. Button states follow the reported lifecycle.
        """
        # Digital Twin page status
        self.twin_status.setText(f"Digital Twin: {status}")

        # Overview status card and engine indicator
        self.twin_card_value.setText(status)
        self.twin_overview_status.setText(
            f"●  Digital Twin Engine: {status}"
        )

        # Use a neutral/amber status for inactive or transitional states.
        if status == "Running":
            color = "#34D399"
        elif status in ("Error", "Creation Failed"):
            color = "#F87171"
        else:
            color = "#FBBF24"

        self.twin_overview_status.setStyleSheet(
            f"color: {color}; font-size: 13px;"
        )

        if device_count is not None:
            self.twin_device_count.setText(
                f"Virtual hosts: {device_count}"
            )

        # Prevent duplicate starts while the virtual network is running.
        running = status == "Running"
        initializing = status == "Initializing..."
        self.create_twin_button.setEnabled(
            not running and not initializing
        )
        self.stop_twin_button.setEnabled(running)

    def start_digital_twin(self):
        devices = get_saved_devices()

        online_devices = [
            device for device in devices
            if device.get("status") == "Online"
        ]

        if not online_devices:
            QMessageBox.warning(
                self,
                "No Devices",
                "Run LAN Discovery before creating the Digital Twin."
            )
            return

        self.update_twin_status("Initializing...")

        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()

        try:
            # Build the virtual representation from discovered LAN devices.
            topology = self.twin.build_topology(online_devices)

            # Update the visual topology. This alone does not mean Mininet
            # has started; the engine is marked Running only after success.
            self.topology_view.update_topology(topology)

            hosts = topology.get("hosts", [])
            self.twin_table.setRowCount(len(hosts))

            for row, host in enumerate(hosts):
                values = [
                    host.get("name", "Unknown"),
                    host.get("virtual_ip", "Unknown"),
                    host.get("real_ip", "Unknown"),
                    host.get("hostname", "Unknown")
                ]

                for column, value in enumerate(values):
                    self.twin_table.setItem(
                        row,
                        column,
                        QTableWidgetItem(str(value))
                    )

            # Start the actual virtual network.
            result = self.twin.create_network()

            if not result.get("success", False):
                error_message = result.get(
                    "error",
                    result.get("message", "Unknown Mininet error.")
                )
                self.update_twin_status("Creation Failed", 0)

                QMessageBox.warning(
                    self,
                    "Digital Twin Error",
                    str(error_message)
                )
                return

            # Only report Running after create_network confirms success.
            self.update_twin_status("Running", len(hosts))

            QMessageBox.information(
                self,
                "Success",
                "Digital Twin created successfully!"
            )

        except Exception as error:
            self.update_twin_status("Error", 0)
            QMessageBox.critical(
                self,
                "Digital Twin Error",
                str(error)
            )

    def stop_digital_twin(self):
        try:
            result = self.twin.stop_network()

            if result.get("success", False):
                self.update_twin_status("Stopped", 0)

                QMessageBox.information(
                    self,
                    "Digital Twin",
                    result.get("message", "Digital Twin stopped.")
                )
            else:
                QMessageBox.warning(
                    self,
                    "Digital Twin",
                    result.get(
                        "error",
                        result.get(
                            "message",
                            "Unable to stop the virtual network."
                        )
                    )
                )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Digital Twin Stop Error",
                str(error)
            )

    def load_saved_devices(self):
        devices = get_saved_devices()

        # Update total saved-device count
        self.device_count_label.setText(
            f"Saved devices: {len(devices)}"
        )

        self.device_table.setRowCount(len(devices))

        for row, device in enumerate(devices):
            values = [
                device.get("ip_address", "Unknown"),
                device.get("mac_address", "Unknown"),
                device.get("hostname", "Unknown"),
                device.get("vendor", "Unknown"),
                device.get("discovery_source", "Unknown"),
                device.get("status", "Unknown")
            ]

            for column, value in enumerate(values):
                self.device_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(str(value))
                )
    def scan_lan(self):
        self.scan_button.setEnabled(False)
        self.scan_button.setText("Scanning...")
        self.network_status.setText("Discovering LAN devices...")

        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()

        try:
            result = discover_devices(timeout=5)

            if not result["success"]:
                QMessageBox.warning(
                    self,
                    "Discovery Failed",
                    result["error"]
                )
                return

            devices = result["devices"]

            save_devices(devices)
            self.load_saved_devices()
            self.device_count_value.setText(str(len(devices)))

            network = result["network_details"]["network"]

            self.network_status.setText(
                f"Network: {network} | "
                f"New scan found: {len(devices)} devices"
            )

            QMessageBox.information(
                self,
                "Scan Complete",
                f"LAN discovery completed successfully.\n\n"
                f"Devices discovered: {len(devices)}\n"
                f"Devices saved to database."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )

        finally:
            self.scan_button.setEnabled(True)
            self.scan_button.setText("Start LAN Scan")

    def create_placeholder(self, page_name="Module"):
        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel(page_name)
        title.setObjectName("PageTitle")

        description = QLabel(
            "This module will be implemented in the next "
            "development phase."
        )
        description.setObjectName("Muted")
        description.setWordWrap(True)

        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(description)
        layout.addStretch()

        return page

    def change_page(self, index):
        self.stack.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)

    def create_network_topology(self, page_name="Network Topology"):
        self.topology_view = TopologyView(self.twin.topology)
        return self.topology_view


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    test_user = {
        "id": 1,
        "username": "Developer",
        "email": "developer@twinguard.local",
        "created_at": "Development Mode"
    }

    window = DashboardWindow(test_user)
    window.show()

    sys.exit(app.exec())
