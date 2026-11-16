"""Periodic TCP client for observing a persistent connection in Wireshark."""

import argparse
import logging
import socket
import time

MAX_MESSAGE_SIZE = 1024
MAX_RESPONSE_SIZE = MAX_MESSAGE_SIZE + len(b"ACK ")
LOGGER = logging.getLogger(__name__)


def run_client(host: str, port: int, interval: float) -> None:
    """Send numbered PING messages and log each server response."""
    with socket.create_connection((host, port), timeout=5) as connection:
        connection.settimeout(10)
        LOGGER.info("Connected: %s -> %s", connection.getsockname(), connection.getpeername())

        with connection.makefile("rb") as reader:
            sequence = 1
            while True:
                message = f"PING {sequence}\n"
                connection.sendall(message.encode("utf-8"))
                LOGGER.info("Sent: %s", message[:-1])

                response = reader.readline(MAX_RESPONSE_SIZE + 1)
                if not response:
                    LOGGER.warning("Server closed the connection")
                    return

                if len(response) > MAX_RESPONSE_SIZE or not response.endswith(b"\n"):
                    LOGGER.error("Invalid response frame")
                    return

                LOGGER.info("Received: %s", response[:-1].decode("utf-8"))
                sequence += 1
                time.sleep(interval)


def main() -> None:
    parser = argparse.ArgumentParser(description="TCP heartbeat client for a controlled lab")
    parser.add_argument("--host", default="127.0.0.1", help="Server IP address")
    parser.add_argument("--port", type=int, default=9000, help="Server TCP port")
    parser.add_argument("--interval", type=float, default=2.0, help="Seconds between messages")
    args = parser.parse_args()
    if args.interval <= 0:
        parser.error("--interval must be greater than 0")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )
    try:
        run_client(args.host, args.port, args.interval)
    except KeyboardInterrupt:
        LOGGER.info("Client stopped")
    except (OSError, UnicodeDecodeError) as exc:
        LOGGER.error("Connection failed or interrupted: %s", exc)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
