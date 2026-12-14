# Dashboard

The project includes a graphical interface built with Tkinter to manage the client and server processes and display application logs.

<div align="center">
  <img src="../imgs/dashboard.png" alt="TCP lab dashboard" width="850">
  <p><i>Dashboard running in local mode.</i></p>
</div>

## Requirements

- Python 3.10+
- Tkinter

On Ubuntu or Debian, install Tkinter if it is missing:

```bash
sudo apt install python3-tk
```

## Launch

Open the project in PyCharm and select the configured Python interpreter.

Run `src/ui/lab_gui.py`.

## Local Mode

The dashboard allows users to:

- Start and stop the client and server.
- Observe application messages.
- Monitor connection status.
- View application logs.

## Implementation

The interface uses the existing Python scripts as subprocesses.

The dashboard is optional and does not replace Wireshark for packet analysis.

For the Docker-based exercise, follow the [Lab Guide](../lab/lab-guide.md).