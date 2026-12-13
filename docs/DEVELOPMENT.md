# Development Guide

## Requirements

- Python 3.10+
- Docker and Docker Compose
- Wireshark (optional)

## Local Setup

Create a Python virtual environment from the project root.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Project Structure

| Path | Description |
|---|---|
| `src/` | TCP laboratory implementation |
| `src/ui/` | Graphical interface |
| `tests/` | Automated tests |
| `docs/` | Project documentation |
| `docs/captures/` | Network traffic captures |
| `compose.yaml` | Docker service configuration |
| `Dockerfile` | Container image configuration |

## Testing

Run the test suite from the project root.

```bash
python -m unittest discover -s tests -v
```

## Continuous Integration

GitHub Actions runs the automated tests on pushes and pull requests to the main branch.

Results are available in the Actions tab of the repository.

## Validation

Before submitting changes, verify that:

- The client and server communicate correctly.
- Automated tests pass.
- Network captures match the observed application behavior.
- The laboratory network remains isolated.

## Troubleshooting

| Problem | Check |
|---|---|
| Docker is unavailable | Docker installation and service status |
| Python import error | Virtual environment and dependencies |
| Tests fail | Test output and application logs |
| Capture cannot be opened | Wireshark installation and file path |