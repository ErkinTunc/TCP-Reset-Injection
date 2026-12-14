# Security Analysis

## TCP Reset

TCP uses FIN for graceful connection termination and RST for abrupt termination.

A legitimate RST can occur because of an application error or an aborted connection. A forged RST can be used to interrupt an established connection.

<div align="center">
  <img src="../imgs/fin-vs-rst.svg" alt="FIN and RST comparison" width="750">
  <p><i>Graceful termination compared to abrupt termination.</i></p>
</div>

## Security Impact

TCP reset injection primarily affects availability.

- Interrupted communication
- Disrupted data transfers
- Denial of service (DoS)

The attack does not, by itself, provide access to transmitted data.

## Protection Mechanisms

<div align="center">

| Mechanism | Purpose |
|---|---|
| RFC 5961 | Improves TCP reset validation. |
| Anti-spoofing | Reduces packets with forged source addresses. |
| IPsec | Protects network-layer communication. |
| TCP-AO | Authenticates TCP segments. |

</div>

TLS protects application data but does not prevent TCP connection resets.

## Limitations

The presence of an RST segment does not necessarily indicate an attack. Legitimate resets also occur.

Network captures should be compared with application logs before drawing conclusions.

This project studies a protocol-level attack rather than a specific CVE.

## References

- [RFC 9293 - Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 5961 - Improving TCP Robustness](https://www.rfc-editor.org/rfc/rfc5961.html)