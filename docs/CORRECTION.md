# Lab Correction - TCP Reset Injection

## 1. Environment Setup

The server should be running and healthy, and the client should continuously exchange PING and ACK messages with the server.

## 2. Normal TCP Communication

**Q1. Which TCP flags are used to establish a connection?**

TCP establishes a connection through a three-way handshake:

1. SYN
2. SYN-ACK
3. ACK

**Q2. How can you identify data exchanged between the client and server?**

TCP segments containing a payload indicate data transmission. The application logs also show PING messages and their corresponding ACK responses.

## 3. Connection Termination

**Q3. What is the difference between FIN and RST?**

<div align="center">
  <img src="imgs/fin-vs-rst.svg" alt="FIN and RST comparison" width="750">
</div>

<div align="center">

| FIN | RST |
|---|---|
| Graceful termination | Abrupt termination |
| Closes one direction of communication | Resets the connection when accepted |
| Supports orderly completion | May interrupt pending data transfers |

</div>

**Q4. What happens when a TCP connection is reset?**

The connection is terminated abruptly when the reset is accepted. The application may receive a connection reset error, and pending communication may be interrupted.

## 4. TCP Reset Injection

**Q5. What distinguishes a legitimate reset from a forged reset?**

A legitimate reset originates from a genuine TCP endpoint. A forged reset impersonates an endpoint without its authorization.

The RST flag alone cannot establish whether a reset is legitimate or forged.

**Q6. What evidence confirms that a connection has been interrupted?**

- Application logs indicating a connection error.
- Interruption of the expected PING and ACK exchange.
- Network captures consistent with the interruption.

These observations confirm connection interruption but do not necessarily establish that an injection attack occurred.

**Q7. Does every received RST segment terminate a connection?**

No. TCP implementations validate reset segments before accepting them. Invalid segments may be rejected.

RFC 5961 introduces stricter validation mechanisms.

## 5. Security Analysis

**Q8. Which security property is affected by TCP reset injection?**

Availability. The attack disrupts communication without necessarily compromising confidentiality or integrity.

**Q9. Does TLS prevent TCP reset injection?**

No. TLS protects application data but relies on the underlying TCP connection. An accepted TCP reset can still interrupt communication.

**Q10. How can the risk of forged TCP resets be reduced?**

- TCP reset validation according to RFC 5961.
- Network anti-spoofing mechanisms.
- TCP Authentication Option (TCP-AO).
- IPsec authentication.

## 6. Expected Results

| Scenario | Expected Result | Verified |
|---|---|---|
| Normal communication | Continuous data exchange | Yes |
| Graceful termination | Orderly connection closure | Yes |
| Abortive termination | Abrupt connection closure | Yes |
| Forged reset — `seq = RCV.NXT` | Client interrupted (`ConnectionResetError`) | Yes (expected) |
| Forged reset — `seq ≠ RCV.NXT` | RST ignored (RFC 5961), connection preserved | Yes (wrong) |

## Conclusion

TCP reset injection demonstrates how a transport-layer mechanism can affect network availability. Legitimate resets and forged resets must be distinguished before concluding that an attack has occurred.

## References

- [RFC 9293 - Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 5961 - Improving TCP Robustness](https://www.rfc-editor.org/rfc/rfc5961.html)
- [Security Analysis](security_analysis.md)
- [Lab Guide](LAB.md)