# Lab Architecture

The lab runs inside an isolated Docker network. Docker Compose manages three services: `client`, `server` and `observer`.

## Components

| Service | Role |
|---|---|
| Client | Sends messages to the server. |
| Server | Receives messages and sends responses. |
| Observer | Used to study TCP communication and reset scenarios. |

## Network

The containers communicate through a private Docker network. No ports are exposed to the host.

## Communication

The client periodically sends messages to the server:

```
Client: PING 1
Server: ACK PING 1
Client: PING 2
Server: ACK PING 2
```

The communication takes place over an established TCP connection.

Note that `ACK PING` is an application-level response, not a TCP ACK flag.

## Observation

Application logs and network captures are used to study connection behavior and distinguish normal termination from abrupt termination.

The provided captures are available in `docs/captures/`.

All experiments must remain within the isolated lab environment.