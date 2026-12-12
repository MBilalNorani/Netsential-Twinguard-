from modules.digital_twin import DigitalTwin
from modules.device_store import get_saved_devices


def main():
    print("\n========== NETSENTINEL DIGITAL TWIN ==========\n")

    # Load devices from our database
    devices = get_saved_devices()

    online_devices = [
        device for device in devices
        if device.get("status") == "Online"
    ]

    print("Online LAN devices:", len(online_devices))

    if not online_devices:
        print("No online devices found. Run LAN Discovery first.")
        return

    # Build the virtual topology
    twin = DigitalTwin()
    topology = twin.build_topology(online_devices)

    print("\nVirtual hosts:")
    for host in topology["hosts"]:
        print(
            host["name"],
            "| Virtual IP:", host["virtual_ip"],
            "| Real IP:", host["real_ip"]
        )

    print("\nCreating Mininet network...")

    result = twin.create_network()

    if not result["success"]:
        print("Digital Twin creation failed:", result["error"])
        return

    print(result["message"])

    try:
        print("\nTesting virtual host connectivity...")
        twin.network.pingAll()

    finally:
        print("\nStopping Digital Twin...")
        print(twin.stop_network())

    print("\n========== TEST COMPLETE ==========\n")


if __name__ == "__main__":
    main()