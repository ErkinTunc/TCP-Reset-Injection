# Lab Correction - TCP Reset Injection

M1 Computer Science - Network Security

The five required questions assess observation and understanding, not memorization. Short answers in the student's own words are sufficient.

## Required questions

**Q1. Which three flag combinations establish the connection?**

SYN -> SYN-ACK -> ACK. The client requests a connection, the server acknowledges and responds with its own SYN, and the client acknowledges the server's SYN.

**Q2. What is the difference between the two termination captures?**

Capture 02 shows graceful termination with FIN; capture 03 shows abrupt termination with RST. FIN closes one direction of communication, allowing the other endpoint to finish sending data. An accepted RST aborts the connection.

**Q3. Recorded observations**

| Observation | A | B |
|---|---|---|
| RST visible in Wireshark? | Yes | Yes |
| Client reports a connection reset error? | Yes | No |
| PING / ACK PING exchange continues? | No | Yes |

The client logs and captures are linked in the [Lab Guide](lab-guide.md). These are the recorded results, not a guarantee of identical behavior on every system.

**Q4. Does every received RST terminate a TCP connection?**

No. Both captures contain an RST, but only scenario A shows an interrupted connection. TCP validates incoming segments against connection state. RFC 5961 strengthens reset validation. A visible RST is evidence of reception at the capture point, not necessarily acceptance by TCP.

**Q5. Which security property is primarily affected?**

Availability: an accepted forged reset interrupts communication. It does not by itself disclose application data or modify its content.

## Bonus answers

**B1. Data or acknowledgment?** A TCP segment with a non-zero payload length carries data. A pure ACK has no payload. The ACK flag can also appear on data segments. `ACK PING` is a message defined by the application.

**B2. Application behavior?** A read or write may fail with a connection reset error. Pending communication can be interrupted and the application may need to reconnect.

**B3. Is the RST flag enough to prove forgery?** No. A genuine endpoint can send a reset too. The known experimental setup establishes the origin in this lab; the flag alone does not.

**B4. Does TLS prevent resets?** No. TLS protects application data but relies on the underlying TCP connection. An accepted TCP reset can interrupt a TLS session.

**B5. Possible protections?** Any two of the following with a correct explanation are sufficient:

- RFC 5961: stricter validation of reset segments.
- Anti-spoofing filters: reduce traffic with forged source addresses.
- TCP-AO: authenticates TCP segments when supported and configured at both endpoints.
- Authenticated IPsec: protects IP traffic against unauthorized modification or injection when properly configured.

## Further reading

[Experimental Validation](../technical/experimental-validation.md) | [Security Analysis](../technical/security-analysis.md) | [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293.html) | [RFC 5961](https://www.rfc-editor.org/rfc/rfc5961.html)
