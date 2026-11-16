# Developer Guide — TCP Reset Injection Lab

A quick, reproducible guide to running and testing the TCP client/server. No external Python packages are needed for the basic lab or its unit tests.

## Requirements

- Python 3.10+ (the project uses modern Python type hints)
- Two terminals
- Optional: Wireshark for packet inspection
- Optional: `pytest` and `pytest-html` for an HTML test report

> **Windows:** Use `python` in PowerShell. The command `python3` may not be available.
> **Linux:** Replace `python` with `python3` if necessary.

Run the commands below from the **repository root** (the folder containing `src/` and `tests/`).

## 1. Run locally

**Terminal 1 — start the server:**

```powershell
python src/tcp_server.py
```

**Terminal 2 — start the client:**

```powershell
python src/tcp_client.py
```

The client sends `PING 1`, `PING 2`, ... every two seconds; the server replies with `ACK PING 1`, `ACK PING 2`, ... over the **same TCP connection**.

Stop the client and server with **Ctrl+C**.

Defaults: host `127.0.0.1`, TCP port `9000`, client interval `2` seconds.

## 2. Run automated tests

No running server or client is required: the test suite creates its own sockets.

```powershell
python -m unittest discover -s tests -v
```

Expected result with the current suite:

```text
Ran 9 tests in ...s

OK
```

The tests cover acknowledgements, repeated messages, UTF-8, message-size limits, malformed messages, disconnections, and a real localhost TCP connection.

## 3. Generate a visual HTML test report (optional)

Install the reporting tools once:

```powershell
python -m pip install pytest pytest-html
```

**Windows PowerShell:**

```powershell
New-Item -ItemType Directory -Force reports | Out-Null
python -m pytest tests -v --junitxml=reports/test-results.xml --html=reports/test-report.html --self-contained-html
start .\reports\test-report.html
```

**Linux:**

```bash
mkdir -p reports
python3 -m pytest tests -v --junitxml=reports/test-results.xml --html=reports/test-report.html --self-contained-html
xdg-open reports/test-report.html
```

- `reports/test-report.html`: browser-friendly test results.
- `reports/test-results.xml`: machine-readable JUnit XML for CI tools.

Add `reports/` to `.gitignore`; generated test reports should not normally be committed.

## 4. Observe TCP traffic (optional)

1. Start the server and client as in step 1.
2. Open Wireshark and capture on the **loopback interface** for local runs (`lo` on Linux; the Npcap loopback adapter on Windows, if installed).
3. Apply this display filter:

   ```text
   tcp.port == 9000
   ```

4. Look for the TCP handshake and application data. To focus on reset packets, use `tcp.flags.reset == 1`.

> The client/server is a **baseline connection**, not the RST injection itself. Seeing an RST in a capture does not by itself prove an injection attack succeeded.

## 5. Run across separate lab machines (optional)

Use an isolated, authorized virtual network. On the server machine:

```bash
python3 src/tcp_server.py --host 0.0.0.0 --port 9000
```

On the client machine, replace `SERVER_IP` with the server's address:

```bash
python3 src/tcp_client.py --host SERVER_IP --port 9000 --interval 2
```

Check that the machines can reach each other and that the lab firewall permits TCP port `9000`. Only the basic TCP application is covered here; a separate authorized RST simulation requires its own setup and validation.

## 6. Continuous integration

The GitHub Actions workflow at `.github/workflows/ci.yml` runs:

```bash
python -m unittest discover -s tests -v
```

It is triggered by pushes and pull requests targeting `main`. Review results in **GitHub → Actions → CI → test**. The workflow currently runs tests; it does **not** publish the optional HTML report.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `python3` not found on Windows | Use `python` or `py` instead. |
| `Connection refused` | Start the server first; verify host and port. |
| Port `9000` already in use | Stop the old server or pass the same alternate `--port` to both scripts. |
| `No module named pytest_html` | Run `python -m pip install pytest-html`. |
| Wireshark shows no local traffic | Capture on the loopback interface, not Wi-Fi/Ethernet. |

## Project layout

```text
src/
  tcp_server.py
  tcp_client.py
tests/
  test_tcp_lab.py
.github/workflows/
  ci.yml
docs/
  DEVELOPMENT.md
```

**Done when:** The client receives repeated `ACK` messages, all nine tests pass, and the GitHub Actions job is green.
