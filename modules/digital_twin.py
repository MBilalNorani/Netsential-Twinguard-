import subprocess
import re
from mininet.net import Mininet
from mininet.topo import Topo
from mininet.node import OVSSwitch


class DigitalTwin:

    def __init__(self):
        self.topology = {
            "hosts": [],
            "switches": [],
            "links": []
        }

    def check_mininet(self):
        """Check whether Mininet is installed."""

        try:
            result = subprocess.run(
                ["mn", "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )

            return {
                "success": result.returncode == 0,
                "version": result.stdout.strip() or result.stderr.strip()
            }

        except FileNotFoundError:
            return {
                "success": False,
                "error": "Mininet is not installed."
            }

        except Exception as error:
            return {
                "success": False,
                "error": str(error)
            }

    def build_topology(self, devices):
        """
        Convert online LAN devices into virtual host definitions.
        """

        self.topology = {
            "hosts": [],
            "switches": ["s1"],
            "links": []
        }

        host_number = 1

        for device in devices:

            # Ignore devices that are offline
            if device.get("status") != "Online":
                continue

            virtual_host = {
                "name": f"h{host_number}",
                "virtual_ip": f"10.0.0.{host_number}/24",
                "real_ip": device.get("ip_address", "Unknown"),
                "mac_address": device.get("mac_address", "Unknown"),
                "hostname": device.get("hostname", "Unknown"),
                "vendor": device.get("vendor", "Unknown")
            }

            self.topology["hosts"].append(virtual_host)

            self.topology["links"].append({
                "host": f"h{host_number}",
                "switch": "s1"
            })

            host_number += 1

        return self.topology
    def create_network(self):
        """Create the virtual LAN using Mininet."""

        if not self.topology["hosts"]:
            return {
                "success": False,
                "error": "No online devices available for the Digital Twin."
            }

        try:
            class LANReplica(Topo):

                def build(topo):
                    switch = topo.addSwitch("s1")

                    for host in self.topology["hosts"]:
                        virtual_host = topo.addHost(
                            host["name"],
                            ip=host["virtual_ip"]
                        )

                        topo.addLink(virtual_host, switch)

            topology = LANReplica()

            self.network = Mininet(
                topo=topology,
                switch=OVSSwitch,
                controller=None,
                autoSetMacs=True
            )

            self.network.start()

            return {
                "success": True,
                "message": "Digital Twin created successfully.",
                "host_count": len(self.topology["hosts"])
            }

        except Exception as error:
            return {
                "success": False,
                "error": str(error)
            }
    def stop_network(self):
        """Safely stop the virtual network."""

        if not hasattr(self, "network") or self.network is None:
            return {
                "success": False,
                "message": "No active Digital Twin network."
            }

        try:
            self.network.stop()
            self.network = None

            return {
                "success": True,
                "message": "Digital Twin stopped successfully."
            }

        except Exception as error:
            return {
                "success": False,
                "error": str(error)
            }