# TCP Reset Injection

M1 Computer Science — Network Security  
ISIMA / Université Clermont Auvergne — 2026–2027

## About the lab

This lab studies how TCP connections are established, closed and reset. The aim is to understand why a forged reset can affect the availability of a connection and how TCP implementations reduce this risk.

The project includes a TCP client and server, an isolated Docker environment, a graphical interface and packet captures for analysis in Wireshark.

<div align="center">
  <img src="docs/imgs/docker-architecture.svg" alt="Docker lab architecture" width="700">
</div>

## Requirements

- Docker with Docker Compose ([installation](https://docs.docker.com/get-docker/))
- [Wireshark](https://www.wireshark.org/download.html)
- Basic knowledge of TCP/IP

Python is only needed on the host if you want to run the application or its tests outside Docker.

## Getting started

```bash
git clone https://github.com/ErkinTunc/TCP-Reset-Injection.git
cd TCP-Reset-Injection
docker compose build
```

Build the images while you have internet access. The running containers use an internal Docker network, so the lab can then be used offline.

Start with the [Lab Guide](docs/LAB.md). It covers normal TCP communication, connection termination and the analysis of two recorded reset experiments. Keep all experiments within the isolated laboratory environment.

## Documentation

| Document | Content |
|---|---|
| [Lab Guide](docs/LAB.md) | Student exercises |
| [PDF Lab Guide](docs/tcp-reset-injection-lab-guide.pdf) | Printable version |
| [Lab Correction](docs/CORRECTION.md) | Answers and expected observations |
| [Experimental Validation](docs/validation.md) | Test results, captures and limitations |
| [Architecture](docs/architecture.md) | Services and Docker network |
| [Security Analysis](docs/security_analysis.md) | Security impact and protections |
| [Development Guide](docs/DEVELOPMENT.md) | Local setup and automated tests |
| [Dashboard](docs/dashboard.md) | Optional graphical interface |

## Authors

- [Erkin Tunc BOYA](https://github.com/ErkinTunc)
- [Miroslav PENKOV](https://github.com/PENKOV-Miroslav)
- [Mohamed Rayen TOUATI](https://github.com/RaYenTouati)

## References

- [RFC 9293 — Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 5961 — Improving TCP's Robustness to Blind In-Window Attacks](https://www.rfc-editor.org/rfc/rfc5961.html)

## License

[MIT](LICENSE)
