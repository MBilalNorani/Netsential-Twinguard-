import subprocess
import re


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