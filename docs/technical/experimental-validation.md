# Experimental Validation

This document records the results obtained during development. The captures and logs are provided so that students can compare network-level observations with application behavior.

## 1. Automated tests

The automated test suite passed on Windows and Ubuntu through GitHub Actions. See the [CI history](https://github.com/ErkinTunc/TCP-Reset-Injection/actions).

CI results cover the automated test suite; they do not, on their own, establish that every Docker or GUI experiment works.

## 2. Docker validation

The original healthcheck opened additional TCP connections while the server was already handling a client. This eventually caused healthcheck timeouts. The check was changed to inspect the listening state without opening another connection.

The client image also includes packet capture tools through the `server-capture` build target. On a Docker bridge, unicast traffic is not automatically visible on every container's interface. A capture on the observer is therefore not a substitute for a capture at the appropriate endpoint.

The following results were recorded during baseline validation:

| Check | Result |
|---|---|
| Docker Compose configuration | Passed |
| Container startup | Passed |
| Server healthcheck | Healthy |
| Client connection | Passed |
| Continuous communication | Passed |
| Observed uptime | 6 minutes |
| Healthcheck failing streak | 0 |
| Packets captured / dropped | 27 / 0 |

## 3. Application logs

After the healthcheck correction, the client and server exchanged messages normally. The recorded logs contain, for example:

```text
client-1 | INFO Sent: PING 397
client-1 | INFO Received: ACK PING 397
server-1 | INFO Received: PING 397
```

<div align="center">
  <img src="../imgs/docker-logs.png" alt="Client and server logs" width="650">
</div>

`ACK PING` is an application response, not a TCP ACK segment.

## 4. Network captures

| Scenario | Capture |
|---|---|
| Normal TCP communication | [PCAPNG](../captures/01-normal-tcp-communication.pcapng) |
| Graceful termination | [PCAPNG](../captures/02-graceful-tcp-termination.pcapng) |
| Abortive termination | [PCAP](../captures/03-abortive-tcp-termination.pcap) |
| Normal Docker communication | [PCAP](../captures/04-docker-normal-tcp-communication.pcap) |
| Forged reset - accepted in the recorded experiment | [PCAPNG](../captures/05-forged-reset-expected.pcapng) |
| Forged reset - connection preserved in the recorded experiment | [PCAPNG](../captures/05-forged-reset-wrong.pcapng) |

## 5. Recorded reset experiments

Two reset experiments were documented in the isolated laboratory under controlled conditions.

### Scenario A - connection interrupted

| Source | Reported observation |
|---|---|
| [Client log](../captures/05-forged-reset-expected.client.log) | `Connection reset by peer` |
| [Server log](../captures/05-forged-reset-expected.server.log) | No further PING received |
| [Packet capture](../captures/05-forged-reset-expected.pcapng) | RST segment visible |

The client reports a reset error and normal communication stops.

### Scenario B - connection preserved

| Source | Reported observation |
|---|---|
| [Client log](../captures/05-forged-reset-wrong.client.log) | PING / ACK PING exchange continues |
| [Server log](../captures/05-forged-reset-wrong.server.log) | Communication continues |
| [Packet capture](../captures/05-forged-reset-wrong.pcapng) | RST segment visible |

The capture contains a reset, but the application continues communicating. This is consistent with TCP rejecting a reset that fails its validation checks.

## 6. Limitations

- A healthy server check confirms that it is listening, not that it is exchanging application data.
- Seeing a reset at an interface does not prove that TCP accepted it. Application logs provide additional evidence.
- A reset can be legitimate. The origin of the reset is known from the controlled experiment, not from its flag alone.
- The recorded experiments describe the tested environment; other TCP implementations may behave differently.
- The captures and CI results do not replace a final end-to-end check of the merged project.

## 7. Conclusion

Normal communication, graceful termination and abortive termination were documented through captures. The two recorded forged reset experiments also provide experimental evidence of different connection outcomes: one interrupted the client, while the other left the connection active.

The observations illustrate the impact of an accepted reset on availability and the importance of TCP reset validation. They are supported by the recorded packet captures and application logs. Automated tests passed separately through CI.
