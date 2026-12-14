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

### 4.1 Préparation

Three services active on the isolated network `10.10.0.0/24` : A client (`10.10.0.10`),
B serveur (`10.10.0.20:9000`), M/observer (`10.10.0.30`).

```bash
docker compose up -d server client observer
docker compose ps
```
### 4.2 Fenêtre de tir

Un RST forgé n'est accepté que si son `seq` égale le `RCV.NXT` du client
au moment de son arrivée. Le ACK légitime du serveur fait avancer ce
`RCV.NXT`. Pour élargir la fenêtre, on retarde l'egress du serveur :

```bash
docker compose exec server tc qdisc add dev eth0 root netem delay 1500ms
```

### 4.3 Extraction des paramètres

With Wireshark, pick up on package A → B :

tcp.srcport → port client (short-lived)
tcp.ack → expected seq` of the forged RST

```bash
docker compose exec server tshark -i eth0 \
  -f 'src host 10.10.0.10 and dst host 10.10.0.20 and tcp dst port 9000 and not tcp[13] & 7' \
  -T fields -e tcp.srcport -e tcp.ack -E separator=, -c 1
```

### 4.4 Scenario «seq expected»

```bash
docker compose exec observer python3 -u src/rst_simulation.py \
  --mode inject --client-port <PORT> --seq <SEQ> \
  --sequence-mode expected --iface eth0 \
  --send --confirm-isolated-lab
```
Expected result: the client raises ConnectionResetError, the server remains
stuck on readline. RST appears in the screenshot with src=10.10.0.20
whereas it comes from Mr.

### 4.5 "Incorrect sequence" scenario (RFC 5961)

Restart the client (ISN changes with each session), subject to
New PORT/SEQ, then:
```bash
docker compose exec observer python3 -u src/rst_simulation.py \
  --mode inject --client-port <PORT> --seq <SEQ> \
  --sequence-mode wrong --iface eth0 \
  --send --confirm-isolated-lab
```
Expected result: the RST is received but rejected by the client’s TCP stack, the connection continues normally.

### 4.6 Automation
The wrapper scripts/demo_injection.sh links steps 4.2 to 4.5:
```bash
./scripts/demo_injection.sh expected
./scripts/demo_injection.sh wrong
```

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