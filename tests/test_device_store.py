from modules.lan_discovery import discover_devices
from modules.device_store import save_devices, get_saved_devices


def main():
    print("\n========== NETSENTINEL DEVICE STORAGE ==========\n")

    print("[1] Discovering LAN devices...")
    result = discover_devices(timeout=5)

    if not result["success"]:
        print("Discovery failed:", result["error"])
        return

    devices = result["devices"]
    print(f"Discovered {len(devices)} devices.")

    print("\n[2] Saving devices to database...")
    save_devices(devices)
    print("Devices saved successfully.")

    print("\n[3] Reading saved devices...")
    saved_devices = get_saved_devices()

    for device in saved_devices:
        print(
            f"IP: {device['ip_address']:<18} "
            f"MAC: {device['mac_address']:<20} "
            f"HOST: {device['hostname']}"
        )

    print("\n========== TEST COMPLETE ==========\n")


if __name__ == "__main__":
    main()