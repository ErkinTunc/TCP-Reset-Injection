# TCP Reset Injection

M1 Computer Science - Network Security  
ISIMA / Université Clermont Auvergne - 2026–2027

## Introduction

This lab explores TCP connection resets and their impact on network security.

The objective is to observe TCP communication, understand how a connection can be interrupted, and discuss the limitations of existing protection mechanisms.

Docker is used to provide an isolated environment and simplify the setup.

## Prerequisites

- Docker and Docker Compose
- Basic knowledge of TCP/IP
- Wireshark for packet analysis

## Getting started

Clone the repository:

```bash
git clone https://github.com/ErkinTunc/TCP-Reset-Injection.git
cd TCP-Reset-Injection
```

Follow the instructions in the [Lab Guide](docs/LAB.md).

## Documentation

- [Lab Guide](docs/LAB.md)
- [Security Analysis](docs/security_analysis.md)
- [Developer Guide](docs/DEVELOPMENT.md)

All experiments must remain within the isolated laboratory environment.

## Authors

- [Erkin Tunc BOYA](https://github.com/ErkinTunc)
- [Miroslav PENKOV](https://github.com/PENKOV-Miroslav)
- [Mohamed Rayen TOUATI](https://github.com/RaYenTouati)

## References

- RFC 9293 — Transmission Control Protocol
- RFC 5961 — Improving TCP's Robustness to Blind In-Window Attacks

## License

MIT
