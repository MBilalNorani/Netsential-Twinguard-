
import subprocess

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

        self.network = None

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
        """Convert online LAN devices into virtual host definitions."""

        hosts = []
        links = []

        host_number = 1

        for device in devices:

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

            hosts.append(virtual_host)

            links.append({
                "host": f"h{host_number}",
                "switch": "s1"
            })

            host_number += 1

        self.topology = {
            "hosts": hosts,
            "switches": ["s1"] if hosts else [],
            "links": links
        }

        return self.topology

    def create_network(self):
        """Create the virtual LAN using Mininet."""

        if self.network is not None:
            return {
                "success": False,
                "error": "Digital Twin is already running."
            }

        if not self.topology["hosts"]:
            return {
                "success": False,
                "error": "No online devices available for the Digital Twin."
            }

        network = None

        try:
            hosts = self.topology["hosts"]

            class LANReplica(Topo):

                def build(topo):
                    switch = topo.addSwitch("s1", failMode="standalone")
                    
                    for host in hosts:
                        virtual_host = topo.addHost(
                            host["name"],
                            ip=host["virtual_ip"]
                        )

                        topo.addLink(virtual_host, switch)

            topology = LANReplica()

            network = Mininet(
                topo=topology,
                switch=OVSSwitch,
                controller=None,
                autoSetMacs=True
            )

            network.start()

            self.network = network

            return {
                "success": True,
                "message": "Digital Twin created successfully.",
                "host_count": len(hosts),
                "switch_count": len(self.topology["switches"]),
                "link_count": len(self.topology["links"])
            }

        except Exception as error:

            if network is not None:
                try:
                    network.stop()
                except Exception:
                    pass

            self.network = None

            return {
                "success": False,
                "error": str(error)
            }

    def test_connectivity(self):
        """Test connectivity between virtual hosts."""

        if self.network is None:
            return {
                "success": False,
                "error": "Digital Twin is not running."
            }

        try:
            packet_loss = self.network.pingAll()

            return {
                "success": True,
                "packet_loss": packet_loss,
                "message": (
                    f"Virtual network connectivity test completed. "
                    f"Packet loss: {packet_loss}%"
                )
            }

        except Exception as error:
            return {
                "success": False,
                "error": str(error)
            }

    def stop_network(self):
        """Safely stop the virtual network."""

        if self.network is None:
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
