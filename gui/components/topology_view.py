
import math

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush, QPen, QFont
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsEllipseItem,
    QGraphicsLineItem,
    QGraphicsTextItem,
)


class TopologyView(QWidget):

    def __init__(self, topology, parent=None):
        super().__init__(parent)

        self.topology = topology

        layout = QVBoxLayout(self)

        title = QLabel("Virtual Network Topology")
        title.setObjectName("PageTitle")

        description = QLabel(
            "Logical representation of discovered LAN devices "
            "mapped to their virtual Mininet hosts."
        )
        description.setObjectName("Muted")
        description.setWordWrap(True)

        self.scene = QGraphicsScene(self)

        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(
            self.view.renderHints()
        )
        self.view.setMinimumHeight(500)
        self.view.setBackgroundBrush(QColor("#101827"))
        self.view.setStyleSheet(
            "border: 1px solid #263449; border-radius: 8px;"
        )

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(self.view, 1)

        self.draw_topology()

    def draw_node(self, x, y, label, details, color):
        """Draw one network node."""

        radius = 38

        node = QGraphicsEllipseItem(
            x - radius,
            y - radius,
            radius * 2,
            radius * 2
        )

        node.setBrush(QBrush(QColor(color)))
        node.setPen(QPen(QColor("#D1FAE5"), 2))

        self.scene.addItem(node)

        name = QGraphicsTextItem(label)
        name.setDefaultTextColor(QColor("#FFFFFF"))
        name.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        name.setPos(x - 30, y - 10)

        self.scene.addItem(name)

        info = QGraphicsTextItem(details)
        info.setDefaultTextColor(QColor("#CBD5E1"))
        info.setFont(QFont("Arial", 8))
        info.setTextWidth(180)
        info.setPos(x - 90, y + 45)

        self.scene.addItem(info)

    def draw_topology(self):
        """Draw the switch, hosts and their connections."""

        self.scene.clear()

        hosts = self.topology.get("hosts", [])
        switches = self.topology.get("switches", [])

        if not hosts:
            message = self.scene.addText(
                "No virtual hosts available.\n"
                "Discover LAN devices and build the Digital Twin first."
            )
            message.setDefaultTextColor(QColor("#FFFFFF"))
            message.setPos(50, 50)
            return

        center_x = 400
        center_y = 120
        switch_y = center_y

        # Draw links first so they appear behind the nodes.
        positions = []

        for index, host in enumerate(hosts):
            angle = (2 * math.pi * index / len(hosts)) - math.pi / 2

            x = center_x + 240 * math.cos(angle)
            y = center_y + 230 * math.sin(angle)

            positions.append((x, y))

            line = QGraphicsLineItem(
                center_x, switch_y + 38,
                x, y - 38
            )
            line.setPen(QPen(QColor("#22C55E"), 2))
            self.scene.addItem(line)

        # Draw the virtual switch.
        if switches:
            self.draw_node(
                center_x,
                switch_y,
                "s1",
                "Virtual Switch",
                "#2563EB"
            )

        # Draw each virtual host and its real-device mapping.
        for index, host in enumerate(hosts):
            x, y = positions[index]

            details = (
                f"Real IP: {host.get('real_ip', 'Unknown')}\n"
                f"Virtual IP: {host.get('virtual_ip', 'Unknown')}\n"
                f"Device: {host.get('hostname', 'Unknown')}"
            )

            self.draw_node(
                x,
                y,
                host.get("name", f"h{index + 1}"),
                details,
                "#047857"
            )

        self.scene.setSceneRect(
            self.scene.itemsBoundingRect().adjusted(
                -100, -100, 100, 100
            )
        )

        self.view.fitInView(
            self.scene.sceneRect(),
            Qt.AspectRatioMode.KeepAspectRatio
        )
    def update_topology(self, topology):
        """Update the visualization with the latest topology."""
        self.topology = topology
        self.draw_topology()