# TCP Reset Injection

M1 Computer Science - Network Security  
ISIMA / Université Clermont Auvergne - 2026-2027

## Introduction

This lab explores TCP reset injection and its impact on the availability of network connections.

The objective is to understand TCP reset behavior, analyze network traffic and study possible protection mechanisms.

Docker provides an isolated environment and simplifies the lab setup.

<div align="center">
  <img src="docs/imgs/docker-architecture.svg"
       alt="Docker lab architecture"
       width="700">
</div>

## Prerequisites

- Docker and Docker Compose
- Basic knowledge of TCP/IP
- Wireshark

## Getting Started

Clone the repository:

```bash
git clone https://github.com/ErkinTunc/TCP-Reset-Injection.git
cd TCP-Reset-Injection
```

The lab network uses `internal: true`, which blocks internet access from running containers, so run `docker compose build` once with internet access before using the lab offline.

Follow the [Lab Guide](docs/LAB.md).

## Documentation

- [Lab Guide](docs/LAB.md)
- [Lab Architecture](docs/architecture.md)
- [Security Analysis](docs/security_analysis.md)
- [Development Guide](docs/DEVELOPMENT.md)
- [Dashboard](docs/dashboard.md)

All experiments must remain within the isolated laboratory environment.

## Authors

- [Erkin Tunc BOYA](https://github.com/ErkinTunc)
- [Miroslav PENKOV](https://github.com/PENKOV-Miroslav)
- [Mohamed Rayen TOUATI](https://github.com/RaYenTouati)

## References

- [RFC 9293 - Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 5961 - Improving TCP Robustness](https://www.rfc-editor.org/rfc/rfc5961.html)

## License

[MIT](LICENSE)