
# TCP Reset Injection - Network Security Lab

**Can a single forged TCP packet disrupt a legitimate network connection?**

A hands-on network security lab exploring TCP RST injection, packet spoofing, and connection disruption using **Python, Scapy, and Wireshark**.

## Overview

This project demonstrates how forged TCP Reset (RST) packets can terminate established connections when accepted by the receiving system.

Through a controlled simulation, we explore TCP sequence validation, analyze network traffic, and examine mechanisms that protect against connection disruption.

**Key concepts:** TCP/IP, Packet Injection, IP Spoofing, Network Security, Denial of Service.

## Tech Stack

- **Linux (Ubuntu/Debian):** Isolated laboratory environment
- **Python 3 & Scapy:** TCP packet crafting and injection
- **Wireshark:** Packet capture and traffic analysis

## Getting Started

### 1. Installation

Clone the repository:

```bash
git clone https://github.com/ErkinTunc/TCP-Reset-Injection-lab.git
cd TCP-Reset-Injection-lab
```

Install dependencies:

```bash
sudo apt update
sudo apt install python3-venv wireshark
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Run the Lab

<p align="center">
  Use three Linux machines on an isolated virtual network:
</p>

<p align="center">
  <img src="docs/imgs/lab-machines.svg"
       alt="Laboratory machines and roles"
       width="630">
</p>

<p align="center">
  Configure the laboratory IP addresses and TCP port as required by the scripts.
</p>

**Step 1: Start the server**

```bash
python3 src/tcp_server.py
```

**Step 2: Connect the client**

```bash
python3 src/tcp_client.py
```

**Step 3: Monitor traffic**

Start Wireshark on the server's network interface. To identify TCP Reset packets, apply:

```text
tcp.flags.reset == 1
```

**Step 4: Simulate the attack**

On the attacker machine:

```bash
sudo .venv/bin/python src/rst_simulation.py
```

### 3. Verify the Result

Check whether:

1. Wireshark captures the injected TCP RST packet.
2. The receiving system accepts or rejects the packet.
3. The legitimate TCP connection is interrupted.

**Important:** Capturing an RST packet does not necessarily mean the attack succeeded. TCP sequence validation and security mechanisms may prevent the connection from being reset.

## Documentation

- [Lab Guide (PDF)](docs/tcp-reset-injection-lab-guide.pdf)
- [Network Architecture](docs/architecture.md)
- [Security Analysis](docs/security_analysis.md)
- [Developer Guide -- Setup & Testing](docs/DEVELOPMENT.md)

## Project Status

**In Development:** Academic network security laboratory.

Simulation results and packet captures will be documented after testing.

## Contributors

- [Erkin Tunc BOYA](https://github.com/ErkinTunc)
- [Miroslav PENKOV](https://github.com/PENKOV-Miroslav)
- [Mohamed Rayen TOUATI](https://github.com/RaYenTouati)

**Université Clermont Auvergne | ISIMA | Master's in Computer Science**

---

*For educational purposes only. All experiments must be conducted in isolated, authorized environments.*
