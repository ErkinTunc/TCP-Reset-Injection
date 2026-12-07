"""Compare FIN and RST TCP termination in a local environment."""

import argparse
import socket
import struct
import sys
from enum import Enum


HOST = "127.0.0.1"
TIMEOUT = 3.0
PING = b"PING\n"
ACK = b"ACK\n"


class CloseMode(Enum):
    FIN = "fin"
    RST = "rst"


def expect_line(
    connection: socket.socket,
    expected: bytes,
) -> None:
    # TCP is a byte stream; newline acts as a message delimiter.
    with connection.makefile("rb") as reader:
        received = reader.readline()

    if received != expected:
        raise RuntimeError(
            f"Expected {expected!r}, received {received!r}"
        )


def exchange_messages(
    client: socket.socket,
    server: socket.socket,
) -> None:
    client.sendall(PING)
    expect_line(server, PING)

    server.sendall(ACK)
    expect_line(client, ACK)


def prepare_close(
    server: socket.socket,
    mode: CloseMode,
) -> None:
    if mode is CloseMode.FIN:
        # Half-close: send FIN while keeping the receiving direction open.
        server.shutdown(socket.SHUT_WR)

    elif mode is CloseMode.RST:
        # Linux SO_LINGER: enabled with zero timeout.
        # Forces an abortive close (RST) instead of a graceful close.
        server.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_LINGER,
            struct.pack("ii", 1, 0),
        )

    else:
        raise ValueError(f"Unsupported close mode: {mode!r}")


def observe_peer_close(
    client: socket.socket,
) -> CloseMode:
    try:
        received = client.recv(1)

    except ConnectionResetError:
        return CloseMode.RST

    # An empty byte string indicates an orderly shutdown (EOF).
    if received == b"":
        return CloseMode.FIN

    raise RuntimeError(
        f"Unexpected data after exchange: {received!r}"
    )


def run_experiment(mode: CloseMode) -> CloseMode:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.settimeout(TIMEOUT)

        # Port 0 lets the OS allocate an available ephemeral port.
        listener.bind((HOST, 0))
        listener.listen(1)

        with socket.create_connection(
            listener.getsockname(),
            timeout=TIMEOUT,
        ) as client:
            server, _ = listener.accept()

            with server:
                server.settimeout(TIMEOUT)
                exchange_messages(client, server)
                prepare_close(server, mode)

            # Abortive termination takes effect when the server socket closes.
            return observe_peer_close(client)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "--mode",
        choices=("fin", "rst", "both"),
        default="both",
        help="Select the TCP termination mode to demonstrate.",
    )

    args = parser.parse_args()

    modes = (
        tuple(CloseMode)
        if args.mode == "both"
        else (CloseMode(args.mode),)
    )

    if CloseMode.RST in modes and not sys.platform.startswith("linux"):
        parser.error("The RST demonstration is designed for Linux.")

    for expected in modes:
        observed = run_experiment(expected)

        if observed is not expected:
            raise RuntimeError(
                f"Expected {expected.name}, observed {observed.name}"
            )

        description = (
            "end of stream"
            if observed is CloseMode.FIN
            else "connection reset"
        )

        print(f"{observed.name}: {description}")


if __name__ == "__main__":
    main()