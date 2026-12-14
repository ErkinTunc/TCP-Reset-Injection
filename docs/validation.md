# Experimental Validation

## 1. Automated Tests

The automated test suite was executed successfully on Windows and Ubuntu through GitHub Actions.

[GitHub Actions results](https://github.com/ErkinTunc/TCP-Reset-Injection/actions)

## 2. Docker Validation

The initial TCP healthcheck opened additional connections while the server was handling an active client. This eventually caused healthcheck timeouts.

The healthcheck was updated to inspect the TCP listening state without opening additional connections.

The client uses the `server-capture` image target so `tcpdump` is available inside the isolated lab without installing packages at runtime.

On the Docker bridge, a unicast Ethernet frame addressed to the client's MAC is forwarded to the client's bridge port, not delivered to the server's `eth0`. Capture on the client while sending the test segment from the observer. In PowerShell, run:

```powershell
docker compose up -d --build client
docker compose exec -T client tcpdump -i eth0 -nn -e -vv -w /tmp/client-eth0.pcap
```

Stop the capture with `Ctrl+C` after sending the segment, then inspect captured TCP packets:

```powershell
docker compose exec -T client tcpdump -nn -e -vv -r /tmp/client-eth0.pcap tcp
```

The Ethernet headers (`-e`) show the destination MAC. Find the test segment using its expected source/destination addresses, ports, flags, and sequence values. Its presence confirms that it reached the client's interface; its absence means the segment was not captured there.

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
| Forged reset — expected seq | [PCAPNG](captures/05-forged-reset-expected.pcapng) | Available |
| Forged reset — wrong seq    | [PCAPNG](captures/05-forged-reset-wrong.pcapng)    | Available |

</div>

## 5. Limitations

The Docker healthcheck verifies the TCP listening state. Application logs are used to verify actual communication.

The presence of an RST segment does not establish that a forged reset attack occurred.

## 6. Forged Reset Scenarios

Both scenarios were produced with `scripts/demo_injection.sh`. The script
delays the server egress by 8 s with `tc netem` so the client's `RCV.NXT`
stays stable while the forged RST is sent.

### 6.1 `expected` — seq = RCV.NXT

| Observation | Result |
|---|---|
| Client log | `ERROR Connection failed or interrupted: [Errno 104] Connection reset by peer` |
| Server log | blocked in `readline()`, no further PING received |
| Client capture | RST with `ip.src == 10.10.0.20`, `seq == 1882737843`, `tcp.flags.reset == 1` |

### 6.2 `wrong` — seq = RCV.NXT + 1

| Observation | Result |
|---|---|
| Client log | `Sent: PING n` / `Received: ACK PING n` continues |
| Server log | unaffected |
| Client capture | RST with `ip.src == 10.10.0.20`, `seq == 1822463222` (+1), ignored |

## 7. Conclusion

The Docker environment and normal TCP communication were successfully validated. Automated tests also passed.

The provided network captures support the study of TCP connection behavior. The forged reset scenario requires separate experimental evidence.