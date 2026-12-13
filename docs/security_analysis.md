# Security Analysis

## TCP Reset

TCP uses the FIN flag to close a connection gracefully and the RST flag to terminate it abruptly when accepted.

A forged RST segment can interrupt an established connection. The main security property affected is availability.

## Impact

- Interrupted communication
- Disrupted data transfers
- Denial of service (DoS)

A TCP reset does not provide access to the transmitted data.

## Protection Mechanisms

| Mechanism | Purpose |
|---|---|
| RFC 5961 | Stricter validation of TCP reset segments |
| Anti-spoofing | Reduces packets with forged source addresses |
| IPsec | Protects network-layer communication |
| TCP-AO | Authenticates TCP segments |

TLS protects application data but does not prevent TCP connection resets.

## Limitations

The presence of an RST segment in a network capture does not necessarily mean that an attack succeeded. Legitimate TCP resets also occur.

This project studies a protocol-level attack rather than a specific CVE.

## References

- [RFC 9293 — TCP](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 5961 — TCP Robustness](https://www.rfc-editor.org/rfc/rfc5961.html)