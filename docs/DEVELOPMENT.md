# Developer Guide — TCP Reset Injection Lab

Run all commands from the repository root.

## Requirements

- Python 3.10+
- Two terminals for the client and server
- Linux for the RST demonstration
- Wireshark (optional, for packet inspection)

The local demos and tests use Python's standard library. On Linux, use `python3` if `python` is unavailable. On Windows, use `python` or `py`.

## 1. Run the client and server

Terminal 1:

```bash
python src/tcp_server.py
```

Terminal 2:

```bash
python src/tcp_client.py
```

<div align="center">

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: PING 1
    S-->>C: ACK PING 1
    C->>S: PING 2
    S-->>C: ACK PING 2
```

</div>

The same TCP connection stays open. Messages are sent every two seconds by default. These ACK messages belong to the application, not the TCP header.

Defaults: `127.0.0.1:9000`. Stop both programs with Ctrl+C.

## 2. Compare FIN and RST

On Linux, open a terminal and run:

```bash
python src/rst_simulation.py
```

Expected output:

```text
FIN: end of stream
RST: connection reset
```

| Mode         | Client observes  |
| ------------ | ---------------- |
| `--mode fin` | End of stream    |
| `--mode rst` | Connection reset |

The script creates and closes its own localhost connections. No running client or server is needed. It demonstrates reset behavior, not forged packet injection from a third VM.

On Windows, use `--mode fin` only.

## 3. Run automated tests

```bash
python -m unittest discover -s tests -v
```

| Test file                | Coverage                                              | Tests |
| ------------------------ | ----------------------------------------------------- | ----: |
| `test_tcp_lab.py`        | Messages, validation, disconnections, TCP integration |     9 |
| `test_reset_behavior.py` | FIN and RST behavior                                  |     2 |

With both test files present, expect 11 tests on Linux. The RST test is skipped on non-Linux systems.

### Optional HTML report

```bash
python -m pip install pytest pytest-html
python -m pytest tests -v --junitxml=reports/test-results.xml --html=reports/test-report.html --self-contained-html
```

Create the `reports/` directory first and open `reports/test-report.html` in a browser. Keep generated reports out of Git.

## 4. Observe traffic in Wireshark

Start the capture before running the program. Select the loopback interface (`lo` on Linux, Npcap loopback adapter on Windows).

| What to observe       | Display filter         |
| --------------------- | ---------------------- |
| Client/server traffic | `tcp.port == 9000`     |
| FIN packets           | `tcp.flags.fin == 1`   |
| RST packets           | `tcp.flags.reset == 1` |

The FIN/RST demo uses temporary ports, not port 9000. Identify its TCP stream separately. Compare the capture with the program output: an RST packet alone is not proof of an injection attack.

## 5. Run on separate VMs

Use an isolated virtual network. Replace the example address with the actual server IP.

On the server:

```bash
python3 src/tcp_server.py --host 10.10.0.20 --port 9000
```

On the client:

```bash
python3 src/tcp_client.py --host 10.10.0.20 --port 9000
```

Check connectivity and capture traffic on the lab interface. The three-VM injection experiment is not yet validated.

## 6. Continuous integration

GitHub Actions runs the unittest suite on pushes and pull requests to `main` through [main.yml](../.github/workflows/main.yml). Check **Actions → CI → test**. HTML reports are generated locally, not published by CI.

## Troubleshooting

| Problem                 | Check                                                  |
| ----------------------- | ------------------------------------------------------ |
| Connection refused      | Server running? Correct host and port?                 |
| Port already in use     | Stop the old process or change the port on both sides. |
| No packets in Wireshark | Correct interface and display filter?                  |
| RST mode unavailable    | Run the demo on Linux.                                 |

## Project layout

```text
src/
  tcp_client.py
  tcp_server.py
  rst_simulation.py
tests/
  test_tcp_lab.py
  test_reset_behavior.py
.github/workflows/
  main.yml
```

**Done when:** PING/ACK communication works, FIN and RST produce different outcomes, tests pass, and the Wireshark capture agrees with the observed behavior.
