# Dashboard

The project includes a graphical interface built with Tkinter to simplify interaction with the laboratory.

## Requirements

- Python 3.10+
- Tkinter

On Debian or Ubuntu, Tkinter can be installed separately if required.

## Local Mode

The dashboard provides an interface for managing the client and server processes and displaying their application logs.

## Implementation

The graphical interface is located in `src/ui/`.

It uses the existing Python scripts as subprocesses rather than implementing a separate TCP communication mechanism.

## Limitations

The dashboard is optional and does not replace Wireshark for network packet analysis.

The main lab instructions are available in [LAB.md](LAB.md).