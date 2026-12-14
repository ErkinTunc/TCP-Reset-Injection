# Development Guide

## Requirements

- Python 3.10+
- Docker and Docker Compose
- Wireshark (optional)

## Local Setup

From the project root, create a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For the Docker-based lab, follow the [Lab Guide](../lab/lab-guide.md).

## Project Structure

<div align="center">

| Path | Description |
|---|---|
| `src/` | TCP laboratory implementation |
| `src/ui/` | Graphical interface |
| `tests/` | Automated tests |
| `docs/` | Documentation |
| `docs/captures/` | Network captures |
| `docs/imgs/` | Diagrams and screenshots |
| `compose.yaml` | Docker configuration |
| `Dockerfile` | Container image |

</div>

## Testing

Run the test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

## Continuous Integration

GitHub Actions runs the automated tests on pushes and pull requests to the `main` branch.

The workflow is defined in [main.yml](../../.github/workflows/main.yml).

## Troubleshooting

<div align="center">

| Problem | Check |
|---|---|
| Docker unavailable | Docker service status |
| Python import error | Virtual environment and dependencies |
| Tests fail | Test output and application logs |
| Capture unavailable | File path and Wireshark installation |

</div>

## Validation

Before submitting changes, check that the tests pass, the client and server communicate correctly and the laboratory network remains isolated.

## Related Documentation

- [Lab Architecture](architecture.md)
- [Dashboard](dashboard.md)