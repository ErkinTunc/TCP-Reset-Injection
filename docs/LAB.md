# Lab — TCP Reset Injection

**Estimated duration:** 20 minutes

## Objective

Understand how TCP connections are terminated and why forged reset packets can affect network availability.

## 1. Environment

The lab uses Docker to provide an isolated network with three components:

- **Server:** receives messages from the client.
- **Client:** communicates with the server.
- **Observer:** observes network activity.

All experiments must remain within the laboratory environment.

## 2. Normal TCP communication

Observe the communication between the client and the server.

Open the provided capture `01-normal-tcp-communication.pcapng` in Wireshark.

**Question 1:** Which TCP flags appear during connection establishment?

**Question 2:** How can you determine that data is being exchanged?

## 3. Connection termination

Compare the following captures:

- `02-graceful-tcp-termination.pcapng`
- `03-abortive-tcp-termination.pcap`

**Question 3:** What is the difference between FIN and RST?

**Question 4:** How does an abrupt connection termination affect the application?

## 4. Security analysis

TCP reset injection can interrupt an established connection when a forged reset segment is accepted.

**Question 5:** Which security property is affected by this attack?

**Question 6:** Does receiving an RST segment always result in connection termination?

**Question 7:** Does TLS prevent TCP reset injection?

## References

- RFC 9293 — Transmission Control Protocol
- RFC 5961 — Improving TCP's Robustness to Blind In-Window Attacks