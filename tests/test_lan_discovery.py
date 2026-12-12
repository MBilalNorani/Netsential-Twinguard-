
from modules.lan_discovery import (
    get_network_details,
    discover_devices
)


def main():
    print("\n========== NETSENTINEL LAN DISCOVERY ==========\n")

    print("[1] Detecting network configuration...\n")

    details = get_network_details()

    if "error" in details:
        print("Network detection failed:", details["error"])
        return

    for key, value in details.items():
        print(f"{key}: {value}")

    print("\n[2] Discovering LAN devices...\n")

    result = discover_devices(timeout=3)

    if not result["success"]:
        print("Discovery failed:", result["error"])
        return

    print("Discovered devices:", result["device_count"])
    print("\nDEVICE LIST")
    print("-" * 75)

    for device in result["devices"]:
        print(
            f"IP: {device['ip_address']:<18} "
            f"MAC: {device['mac_address']:<20} "
            f"HOST: {device['hostname']}"
        )

    print("\n========== DISCOVERY COMPLETE ==========\n")


if __name__ == "__main__":
    main()
