# NetSentinel TwinGuard

**NetSentinel TwinGuard** is a Linux-based desktop cybersecurity project focused on creating a virtual representation (digital twin) of an authorized local area network (LAN). The goal is to let an operator inspect the discovered network and test network-security changes in an isolated virtual environment before considering changes to the real network.

> **Project status:** This repository is under active development. The current implementation includes account/login screens, email OTP flows, LAN device discovery and inventory, and an initial Mininet-based digital-twin prototype. Several planned security features are not implemented yet. See [Current implementation](#current-implementation).

## 1. Main objectives

- Discover devices on an authorized local network.
- Maintain an inventory of discovered devices.
- Build an initial virtual LAN topology using Mininet.
- Display network and virtual-topology information in a native desktop GUI.
- Provide a foundation for safely simulating and validating security rules before deployment.

Planned capabilities include firewall-rule simulation, rule-conflict detection, security verification, traffic monitoring, event logging, and automatic rollback. These should be treated as planned work until implemented and tested.

## 2. Technology stack

- **Language:** Python
- **Desktop GUI:** PySide6
- **Virtual network:** Mininet and Open vSwitch
- **LAN discovery:** Scapy and Nmap
- **System/network information:** psutil
- **Database:** SQLite
- **Password hashing:** bcrypt
- **Configuration:** python-dotenv

## 3. Requirements

### Recommended environment

The project is currently developed and tested in a Kali Linux environment. It may work on other Debian-based Linux distributions, but setup commands and package availability can differ.

You will need:

- A 64-bit Debian-based Linux system (Kali Linux or Ubuntu recommended).
- Python 3 and `venv`.
- Git.
- Mininet and Open vSwitch.
- Nmap.
- Root/sudo access for network discovery and Mininet operations.

### Install system packages

On Kali Linux or Ubuntu, open a terminal and run:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip python3-dev \
  build-essential git sqlite3 nftables nmap tcpdump \
  libpcap-dev mininet openvswitch-switch
```

Start Open vSwitch:

```bash
sudo systemctl enable --now openvswitch-switch
```

Check that Mininet is available:

```bash
sudo mn --version
```

If your distribution does not provide Mininet through its package manager, follow the official Mininet installation instructions: https://mininet.org/

## 4. Get the project

Clone the repository:

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd <YOUR-REPOSITORY-FOLDER>
```

Replace the placeholders with the actual GitHub URL and folder name.

## 5. Create the Python environment

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install Python dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Mininet note

Mininet is a system-level dependency and is **not** installed through `requirements.txt`. The project may need access to system-installed Python packages from its virtual environment. If Python cannot import Mininet from `.venv`, edit `.venv/pyvenv.cfg` and set:

```ini
include-system-site-packages = true
```

Then verify:

```bash
.venv/bin/python -c "from mininet.net import Mininet; print('Mininet import OK')"
```

## 6. Configure email OTP (optional)

Email verification and password-reset features use Gmail SMTP when configured.

1. Create a local `.env` file in the project root.
2. Add your own Gmail address and a Gmail App Password:

```env
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_APP_PASSWORD=your_gmail_app_password
```

3. Do not commit `.env` to GitHub. The repository's `.gitignore` should exclude it.
4. If email credentials are not configured, email-based OTP features will not be able to send messages.

Never publish your Gmail App Password, database containing real user data, or other secrets.

## 7. Run the application

From the project root, with the virtual environment activated:

```bash
python main.py
```

The normal startup opens the login window. Create an account and complete email verification if SMTP is configured.

### Permissions

LAN discovery uses packet-level network operations, and Mininet creates virtual network interfaces and switches. These operations may require elevated privileges.

For development/testing, if the relevant feature reports a permissions error, run the application with the virtual-environment interpreter under sudo:

```bash
sudo .venv/bin/python main.py
```

Running a complete GUI as root is not ideal for a production application. A future improvement is to separate privileged network operations from the desktop GUI.

### Open the dashboard directly (development only)

If you need to test the dashboard without going through the login flow:

```bash
python -m gui.pages.dashboard
```

This is a development shortcut; use `python main.py` for the normal application flow.

## 8. Project structure

The current project is organized approximately as follows:

```text
NetSentinel/
├── assets/                 # Images, icons and other assets
├── core/                   # Shared services (email and OTP-related logic)
├── database/               # SQLite database setup and access
├── gui/
│   ├── components/         # Reusable GUI components, including topology view
│   └── pages/              # Login, signup, dashboard and other screens
├── logs/                   # Application log files
├── modules/                # Authentication, LAN discovery, digital twin, etc.
├── tests/                  # Project tests
├── .env                    # Local secrets; do not upload
├── .gitignore
├── main.py                 # Application entry point
└── requirements.txt
```

Some files or folders may be added or renamed as development continues.

## 9. Current implementation

The following components have been developed or tested during the current development stage:

- Native PySide6 login and signup interface.
- SQLite database initialization and user records.
- Password hashing with bcrypt.
- Email OTP verification and password-reset flow (requires SMTP configuration).
- LAN discovery using ARP/Scapy and Nmap.
- A saved device inventory in SQLite.
- An initial Mininet digital-twin topology builder.
- Basic virtual-network connectivity testing with Mininet.
- Dashboard pages for device inventory and digital-twin controls.

### Known limitations / work in progress

- The digital twin is an initial virtual representation, not a complete clone of every physical device or router function.
- Gateway/router modelling and more realistic network topology are still being developed.
- Firewall-rule simulation, conflict analysis, controlled rule deployment, automated verification, rollback, and advanced traffic monitoring are planned or incomplete.
- Device online/offline status and multi-scan inventory handling need further hardening.
- The GUI currently requires elevated privileges for some network operations; privilege separation is a future improvement.

Do not assume a feature is complete merely because it appears in the project roadmap or GUI.

## 10. Tests and troubleshooting

Run tests from the repository root using Python's module form. For example:

```bash
python -m tests.test_auth
```

For LAN discovery, elevated privileges may be required:

```bash
sudo .venv/bin/python -m tests.test_lan_discovery
```

Common checks:

**Mininet is not found**

```bash
sudo mn --version
sudo systemctl status openvswitch-switch
```

**Scapy cannot discover devices**

- Confirm the Linux VM/network interface is connected to the intended LAN.
- A bridged VM network adapter is often needed when scanning the physical LAN from a VM.
- Run the discovery test with the required privileges.
- Only scan networks you own or are explicitly authorized to assess.

**Python cannot import project modules**

Run commands from the repository root, not from inside a subfolder. Prefer `python -m package.module` for project tests.

**Email OTP does not arrive**

- Check that `.env` exists in the project root.
- Confirm that Gmail 2-Step Verification and an App Password are configured.
- Check spam/junk folders.
- Never paste credentials into issue reports or commit them.

## 11. Safety and authorization

Use NetSentinel TwinGuard only on networks and systems that you own or have explicit permission to test. LAN discovery, packet capture, firewall changes, and virtual-network experiments can affect connectivity. Test changes in the isolated Mininet environment first. Do not deploy firewall rules to a real network unless you understand their impact and have authorization.

## 12. Academic project note

This repository represents an actively developed university project. The implementation and documentation will evolve as modules are completed, integrated, and tested. Please use the current code and test results—not future objectives—as the basis for evaluating completed functionality.

## 13. Contact / project information

- **Project:** NetSentinel TwinGuard
- **Project type:** Python-based Linux desktop cybersecurity tool
- **Maintainer:** Add your name and university details here before publishing, if required.
