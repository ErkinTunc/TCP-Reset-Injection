# Lab Architecture

The lab runs inside an isolated Docker network managed by Docker Compose.

<div align="center">
  <img src="../imgs/docker-architecture.svg" alt="Docker lab architecture" width="750">
  <p><i>Docker laboratory architecture.</i></p>
</div>

## Components

<div align="center">

| Service  | Role                                             |
| -------- | ------------------------------------------------ |
| Client   | Sends periodic messages.                         |
| Server   | Receives messages and sends responses.           |
| Observer | Provides a separate environment for observation. |

</div>

## Network

All three containers belong to an internal Docker network.

- No published ports.
- No host networking.
- Restricted observer capabilities.

## Communication

The client and server exchange messages over an established TCP connection.

```text
Client: PING 1
Server: ACK PING 1
Client: PING 2
Server: ACK PING 2
```

`ACK PING` is an application-level response, not a TCP ACK flag.

## Observation

Application logs and Wireshark captures are used to analyze TCP communication and connection termination.

Packet captures are available in [captures/](../captures/).

The observer does not automatically have access to all network traffic. It cannot see unicast client-server traffic on the Docker bridge. Baseline packet capture is therefore performed on the server container's `eth0` interface using `tcpdump`.


## Related Documentation

- [Lab Guide](../lab/lab-guide.md)
- [Security Analysis](security-analysis.md)
