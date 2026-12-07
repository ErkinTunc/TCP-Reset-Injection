# Lab architecture

Three Linux VMs share a private virtual network. No external targets or bridged network interfaces are used during the experiment.

```mermaid
flowchart LR
    subgraph LAB[Isolated virtual network]
        A[Client A] <-->|TCP session| B[Server B]
        M[Simulation / observation M] -.-> A
        A --> E[Evidence: capture and logs]
        B --> E
    end
```

| Role | Example address | Responsibility |
|---|---|---|
| A — Client | 10.10.0.10 | Send periodic messages and record responses |
| B — Server | 10.10.0.20 | Receive messages and reply on TCP port 9000 |
| M — Simulation | 10.10.0.30 | Study controlled reset scenarios |

Addresses are proposed, not verified. Use the actual lab configuration in the final guide.

## Normal communication

The existing Python client sends `PING 1`, `PING 2`, etc. The server replies with `ACK PING 1`, `ACK PING 2`, etc. on the same connection.

These are application messages, not TCP header flags.

The scripts currently default to localhost. Separate VMs need the appropriate lab addresses passed to the existing host options.

## Observation

Capture traffic at the receiving endpoint and keep both application logs. A separate VM on a switched virtual network is not guaranteed to see all unicast traffic.

Before experiments, verify isolation, connectivity, and a working baseline. Record Linux/kernel and tool versions. The final topology and captures must come from the actual lab.
