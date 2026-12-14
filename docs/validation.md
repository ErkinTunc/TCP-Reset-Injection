# Experimental Validation

## 1. Automated Tests

The automated test suite was executed successfully on Windows and Ubuntu through GitHub Actions.

[GitHub Actions results](https://github.com/ErkinTunc/TCP-Reset-Injection/actions)

## 2. Docker Validation

The initial TCP healthcheck opened additional connections while the server was handling an active client. This eventually caused healthcheck timeouts.

The healthcheck was updated to inspect the TCP listening state without opening additional connections.

<div align="center">

| Validation | Result |
|---|---|
| Docker Compose configuration | Passed |
| Container startup | Passed |
| Server healthcheck | Healthy |
| Client connection | Passed |
| Continuous communication | Passed |
| Observed uptime | 6 minutes |
| Healthcheck failing streak | 0 |

</div>

Packets captured: 27, dropped: 0.

## 3. Application Logs

The client and server successfully exchanged messages after the healthcheck correction.

```text
client-1 | INFO Sent: PING 397
client-1 | INFO Received: ACK PING 397
server-1 | INFO Received: PING 397
```

<div align="center">
  <img src="imgs/docker-logs.png" alt="Docker application logs" width="650">
  <p><i>Application-level TCP communication.</i></p>
</div>

## 4. Network Captures

The following captures are provided for packet analysis:

<div align="center">

| Scenario | Capture | Status |
|---|---|---|
| Normal communication | [PCAPNG](captures/01-normal-tcp-communication.pcapng) | Available |
| Graceful termination | [PCAPNG](captures/02-graceful-tcp-termination.pcapng) | Available |
| Abortive termination | [PCAP](captures/03-abortive-tcp-termination.pcap) | Available |
| Normal Docker communication | [PCAP](captures/04-docker-normal-tcp-communication.pcap) | Available |
| Forged reset | Not available | Not independently verified |

</div>

## 5. Limitations

The Docker healthcheck verifies the TCP listening state. Application logs are used to verify actual communication.

The presence of an RST segment does not establish that a forged reset attack occurred.

## 6. Conclusion

The Docker environment and normal TCP communication were successfully validated. Automated tests also passed.

The provided network captures support the study of TCP connection behavior. The forged reset scenario requires separate experimental evidence.