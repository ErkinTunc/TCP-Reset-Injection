# TCP reset: security analysis

## What is a TCP reset?

TCP uses flags to manage a connection. FIN ends one direction of communication cleanly. RST (Reset) aborts the connection when accepted.

## Why is it a security problem?

A forged RST can impersonate a legitimate peer. If accepted, it can interrupt an established TCP session without reading its data.

The main impact is **availability**: a denial of service (DoS).

<div align="center">

```mermaid
flowchart TD
    A[Established TCP connection] --> B[RST received]
    B --> C{TCP validation}
    C -->|Accepted| D[Connection interrupted]
    C -->|Rejected| E[Connection remains open]
    E -.-> F[Challenge ACK in some cases]
    style D fill:#fce8e6,stroke:#b42318,color:#702018
    style E fill:#e6f4ea,stroke:#218739,color:#14532d
```

</div>

## How can we reduce the risk?

| Protection | Purpose |
|---|---|
| RFC 5961 | Stricter reset validation; challenge ACK in certain cases. |
| Anti-spoofing filters | Reduce packets with forged source addresses. |
| IPsec / TCP-AO | Authenticate protected network traffic or TCP segments. |

TLS protects application data but does not authenticate TCP reset flags.

## What should we observe?

Compare the Wireshark capture with the application logs. Seeing an RST alone does not prove an attack succeeded. Legitimate resets also occur.

The lab studies the protocol behavior; it does not yet demonstrate exploitation of a specific CVE.

## References

- [RFC 9293 — TCP](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 5961 — TCP robustness](https://www.rfc-editor.org/rfc/rfc5961.html)
