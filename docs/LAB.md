# TCP Reset Injection Lab

**Estimated duration:** 20 minutes

## Objective

Understand TCP reset injection, observe TCP connection behavior and discuss its impact on network availability.

## 1. Environment Setup

The lab runs inside an isolated Docker network.

<div align="center">
  <img src="imgs/docker-architecture.svg" alt="Lab architecture" width="650">
</div>

Start the client and server from the project root:

```bash
docker compose up -d server client
```

Check the service status:

```bash
docker compose ps
```

<div align="center">
  <img src="imgs/docker-services.png" alt="Docker services" width="750">
</div>

## 2. Normal TCP Communication

Baseline packet capture is performed using `docker compose exec server tcpdump -i eth0 ...`, not on the observer container.

Display the application logs:

```bash
docker compose logs client server
```

<div align="center">
  <img src="imgs/docker-logs.png" alt="Application logs" width="550">
</div>

Open the [normal TCP capture](captures/01-normal-tcp-communication.pcapng) in Wireshark.

<div align="center">
  <img src="imgs/tcp-handshake.png" alt="TCP handshake" width="850">
  <p><i>TCP handshake captured during a local test.</i></p>
</div>

**Q1.** Which TCP flags are used to establish a connection?

**Q2.** How can you identify data exchanged between the client and server?

## 3. Connection Termination

Open and compare the following captures:

- [Graceful termination](captures/02-graceful-tcp-termination.pcapng)
- [Abortive termination](captures/03-abortive-tcp-termination.pcap)

<div align="center">
  <img src="imgs/graceful-termination.png" alt="Graceful TCP termination" width="850">
  <p><i>Connection termination during a local test.</i></p>
</div>

**Q3.** What is the difference between FIN and RST?

**Q4.** What happens when a TCP connection is reset?

## 4. TCP Reset Injection

A forged RST segment can interrupt an established TCP connection if accepted by the receiving system.

Observe the instructor's demonstration and compare the network capture with the application logs.

**Q5.** What distinguishes a legitimate reset from a forged reset?

**Q6.** What evidence confirms that a connection has been interrupted?

**Q7.** Does every received RST segment terminate a connection?

## 5. Security Analysis

**Q8.** Which security property is affected by TCP reset injection?

**Q9.** Does TLS prevent TCP reset injection?

**Q10.** How can the risk of forged TCP resets be reduced?

## 6. Cleanup

Stop the laboratory containers:

```bash
docker compose down
```

## References

- [RFC 9293 - TCP](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 5961 - TCP Robustness](https://www.rfc-editor.org/rfc/rfc5961.html)