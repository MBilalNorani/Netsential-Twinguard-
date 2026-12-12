
import socket
import ipaddress
import subprocess
import xml.etree.ElementTree as ET

import psutil
from scapy.all import ARP, Ether, srp, conf


def get_network_details():
    """Detect the active IPv4 network configuration."""

    try:
        interface, source_ip, gateway = conf.route.route("0.0.0.0")

        addresses = psutil.net_if_addrs()

        for address in addresses.get(interface, []):
            if address.family == socket.AF_INET:
                if address.address == source_ip:

                    network = ipaddress.ip_network(
                        f"{address.address}/{address.netmask}",
                        strict=False
                    )

                    return {
                        "interface": interface,
                        "ip_address": address.address,
                        "netmask": address.netmask,
                        "gateway": gateway,
                        "network": str(network)
                    }

        return {"error": "Could not find IPv4 configuration."}

    except Exception as error:
        return {"error": str(error)}


def get_local_device(details):
    """Add the Kali scanning machine to the inventory."""

    interface = details["interface"]
    addresses = psutil.net_if_addrs()

    mac_address = "Unknown"

    for address in addresses.get(interface, []):
        if address.family == getattr(socket, "AF_PACKET", -1):
            mac_address = address.address
            break

    try:
        hostname = socket.gethostname()
    except Exception:
        hostname = "Unknown"

    return {
        "ip_address": details["ip_address"],
        "mac_address": mac_address,
        "hostname": hostname,
        "status": "Online",
        "discovery_source": "Local Interface"
    }


def discover_arp(details, timeout=5):
    """Discover devices using ARP requests."""

    network = ipaddress.ip_network(details["network"])

    arp_request = ARP(pdst=str(network))
    ethernet_frame = Ether(dst="ff:ff:ff:ff:ff:ff")

    packet = ethernet_frame / arp_request

    answered, _ = srp(
        packet,
        timeout=timeout,
        iface=details["interface"],
        verbose=False
    )

    devices = []

    for _, received in answered:

        ip_address = received.psrc
        mac_address = received.hwsrc

        try:
            hostname = socket.gethostbyaddr(ip_address)[0]
        except (socket.herror, socket.gaierror, OSError):
            hostname = "Unknown"

        devices.append({
            "ip_address": ip_address,
            "mac_address": mac_address,
            "hostname": hostname,
            "status": "Online",
            "discovery_source": "ARP"
        })

    return devices


def discover_nmap(network):
    """Discover hosts and MAC vendor information using Nmap."""

    command = [
        "nmap",
        "-sn",
        "-oX",
        "-",
        str(network)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=120,
        check=False
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip() or "Nmap discovery failed."
        )

    root = ET.fromstring(result.stdout)

    devices = []

    for host in root.findall("host"):

        status = host.find("status")

        if status is None or status.get("state") != "up":
            continue

        ip_address = "Unknown"
        mac_address = "Unknown"
        vendor = "Unknown"

        for address in host.findall("address"):

            if address.get("addrtype") == "ipv4":
                ip_address = address.get("addr")

            elif address.get("addrtype") == "mac":
                mac_address = address.get("addr")
                vendor = address.get("vendor", "Unknown")

        if ip_address == "Unknown":
            continue

        hostname = "Unknown"

        hostnames = host.find("hostnames")

        if hostnames is not None:
            for item in hostnames.findall("hostname"):
                hostname = item.get("name", "Unknown")
                break

        devices.append({
            "ip_address": ip_address,
            "mac_address": mac_address,
            "hostname": hostname,
            "vendor": vendor,
            "status": "Online",
            "discovery_source": "Nmap"
        })

    return devices




def merge_devices(*device_lists):
    """Merge scanner results using IP and normalized MAC addresses."""

    merged = {}

    for device_list in device_lists:
        for device in device_list:

            ip = device.get("ip_address", "Unknown").strip()
            mac = device.get("mac_address", "Unknown").strip().upper()

            # Find an existing device with the same IP.
            matching_key = None

            for key, existing in merged.items():
                if key[0] != ip:
                    continue

                existing_mac = existing.get(
                    "mac_address", "Unknown"
                ).strip().upper()

                if existing_mac == mac:
                    matching_key = key
                    break

                if existing_mac == "UNKNOWN" or mac == "UNKNOWN":
                    matching_key = key
                    break

            if matching_key is None:
                new_device = device.copy()
                new_device["ip_address"] = ip
                new_device["mac_address"] = mac
                merged[(ip, mac)] = new_device
                continue

            existing = merged[matching_key]

            if existing.get("mac_address", "Unknown").upper() == "UNKNOWN":
                existing["mac_address"] = mac

            if existing.get("hostname", "Unknown") == "Unknown":
                existing["hostname"] = device.get(
                    "hostname", "Unknown"
                )

            if device.get("vendor", "Unknown") != "Unknown":
                existing["vendor"] = device["vendor"]

            sources = set(
                existing.get("discovery_source", "").split(", ")
            )
            sources.update(
                device.get("discovery_source", "").split(", ")
            )
            sources.discard("")

            existing["discovery_source"] = ", ".join(sorted(sources))

    return list(merged.values())




def discover_devices(timeout=5):
    """Run all discovery methods and return unified results."""

    details = get_network_details()

    if "error" in details:
        return {
            "success": False,
            "error": details["error"],
            "devices": []
        }

    network = ipaddress.ip_network(details["network"])

    if not network.is_private:
        return {
            "success": False,
            "error": "Discovery is restricted to private networks.",
            "devices": []
        }

    if network.num_addresses > 1024:
        return {
            "success": False,
            "error": "Network is too large for this discovery scan.",
            "devices": []
        }

    try:
        arp_devices = discover_arp(details, timeout)

        nmap_devices = discover_nmap(network)

        local_device = get_local_device(details)

        devices = merge_devices(
            arp_devices,
            nmap_devices,
            [local_device]
        )

        return {
            "success": True,
            "network_details": details,
            "devices": devices,
            "device_count": len(devices)
        }

    except PermissionError:
        return {
            "success": False,
            "error": "Administrator privileges are required.",
            "devices": []
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error),
            "devices": []
        }
