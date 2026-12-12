
from database.db import get_connection


def initialize_device_table():
    """Create or update the network devices table."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS network_devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT NOT NULL,
                mac_address TEXT NOT NULL,
                hostname TEXT DEFAULT 'Unknown',
                vendor TEXT DEFAULT 'Unknown',
                status TEXT DEFAULT 'Online',
                discovery_source TEXT DEFAULT 'Unknown',
                first_seen TEXT DEFAULT CURRENT_TIMESTAMP,
                last_seen TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(ip_address, mac_address)
            )
        """)

        # Check existing columns
        columns = [
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(network_devices)"
            ).fetchall()
        ]

        # Safely migrate existing database
        if "discovery_source" not in columns:
            connection.execute("""
                ALTER TABLE network_devices
                ADD COLUMN discovery_source TEXT DEFAULT 'Unknown'
            """)
        if "vendor" not in columns:
            connection.execute("""
                ALTER TABLE network_devices
                ADD COLUMN vendor TEXT DEFAULT 'Unknown'
            """)

        connection.commit()

def save_devices(devices):
    initialize_device_table()

    with get_connection() as connection:
    # Mark previously discovered devices as offline.
        connection.execute("""
            UPDATE network_devices
            SET status = 'Offline'
        """)

    # Mark devices found in this scan as online.
        for device in devices:
            connection.execute("""
                INSERT INTO network_devices (
                    ip_address,
                    mac_address,
                    hostname,
                    vendor,
                    status,
                    discovery_source
                )
                VALUES (?, ?, ?, ?, ?, ?)

                ON CONFLICT(ip_address, mac_address)
                DO UPDATE SET
                    hostname = excluded.hostname,
                    vendor = excluded.vendor,
                    status = excluded.status,
                    discovery_source = excluded.discovery_source,
                    last_seen = CURRENT_TIMESTAMP
            """, (
                device["ip_address"],
                device["mac_address"],
                device.get("hostname", "Unknown"),
                device.get("vendor", "Unknown"),
                device.get("status", "Online"),
                device.get("discovery_source", "Unknown")
            ))

        connection.commit()

    return True
def get_saved_devices():

    initialize_device_table()

    with get_connection() as connection:

        devices = connection.execute("""
            SELECT * FROM network_devices
            ORDER BY last_seen DESC
        """).fetchall()

    return [dict(device) for device in devices]