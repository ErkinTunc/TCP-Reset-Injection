# Lab Correction — TCP Reset Injection

## 1. Environment setup

The server should be healthy and the client should exchange PING messages and application-level ACK PING responses with the server. A healthy listening socket alone does not prove that the application is communicating correctly.

## 2. Normal TCP communication

**Q1. Which TCP flags are used to establish a connection?**

The three-way handshake consists of SYN (client to server), SYN-ACK (server to client) and ACK (client to server). Students should identify these three segments in the capture.

**Q2. How can you distinguish data segments from acknowledgments without data?**

Inspect the TCP payload length. A segment with a non-zero payload carries data; a pure TCP acknowledgment carries no payload. The ACK flag can also appear on segments carrying data, so it is not sufficient on its own. The PING and ACK PING strings belong to the application protocol.

## 3. Connection termination

**Q3. What is the difference between FIN and RST?**

<div align="center">
  <img src="imgs/fin-vs-rst.svg" alt="FIN and RST comparison" width="750">
</div>

| FIN | RST |
|---|---|
| Orderly shutdown | Abrupt termination if accepted |
| Closes one direction of communication | Aborts the connection |
| Allows the peer to finish sending data | May interrupt pending data transfers |

A normal connection can remain half-closed after the first FIN. In the abortive termination capture, the reset ends the connection abruptly.

**Q4. What might an application experience when its connection is reset?**

A read or write operation may fail with a connection reset error. Data that has not yet been delivered may be lost, and the application may need to establish a new connection.

## 4. TCP reset injection

**Q5. What distinguishes a legitimate reset from a forged reset?**

A legitimate reset originates from a genuine TCP endpoint. A forged reset is made to appear as though it originates from an endpoint. The RST flag alone cannot distinguish the two. The known experimental setup establishes the origin of the reset in this lab.

**Q6. What evidence shows that a connection was interrupted?**

The application reports a connection error and the regular PING / ACK PING exchange stops. A capture showing a reset is useful supporting evidence, but it is not sufficient to establish that the receiver accepted it.

**Q7. Does every received RST terminate a TCP connection?**

No. TCP checks incoming segments against the connection's state. RFC 5961 strengthens reset validation. In the second experiment, the reset is visible but the client continues exchanging messages, showing that the connection was not terminated.

### Recorded observations

| Observation | Scenario A | Scenario B |
|---|---|---|
| RST visible | Yes | Yes |
| Client reports a reset error | Yes | No |
| PING / ACK exchange continues | No | Yes |

These are the observations documented in [Experimental Validation](validation.md), not a guarantee of identical behavior on every TCP implementation.

## 5. Security analysis

**Q8. Which security property is primarily affected?**

Availability: communication is interrupted. A reset does not, by itself, reveal the application data or modify its content.

**Q9. Does TLS prevent a TCP connection from being reset?**

No. TLS protects application data but relies on the transport connection. A reset accepted by TCP can still interrupt a TLS session.

**Q10. How can the risk be reduced?**

- RFC 5961 reset validation: makes TCP more selective about accepting resets.
- Anti-spoofing filters: reduce traffic with forged source addresses.
- TCP Authentication Option (TCP-AO): authenticates TCP segments when supported and configured at both endpoints.
- Authenticated IPsec: can protect IP traffic from unauthenticated modification and injection when properly configured.

## References

- [RFC 9293 — TCP](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 5961 — TCP robustness](https://www.rfc-editor.org/rfc/rfc5961.html)
- [Security Analysis](security_analysis.md)
- [Lab Guide](LAB.md)
