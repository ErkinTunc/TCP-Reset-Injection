"""TCP server for the isolated RST injection lab."""

import argparse
import logging
import socket

MAX_MESSAGE_SIZE = 1024  # Including the terminating newline.
LOGGER = logging.getLogger(__name__)


def handle_client(connection: socket.socket, address: tuple[str, int]) -> None:
    """Reply to newline-delimited messages until the client disconnects."""
    LOGGER.info("Client connected: %s:%d", *address)

    try:
        with connection, connection.makefile("rb") as reader:
            while True:
                payload = reader.readline(MAX_MESSAGE_SIZE + 1)
                if not payload:
                    LOGGER.info("Client disconnected normally: %s:%d", *address)
                    return

                if len(payload) > MAX_MESSAGE_SIZE or not payload.endswith(b"\n"):
                    LOGGER.warning("Invalid message frame; closing connection")
                    return

                try:
                    message = payload[:-1].decode("utf-8")
                except UnicodeDecodeError:
                    LOGGER.warning("Received invalid UTF-8; closing connection")
                    return

                LOGGER.info("Received: %s", message)
                connection.sendall(f"ACK {message}\n".encode("utf-8"))
    except (ConnectionResetError, BrokenPipeError) as exc:
        LOGGER.warning("Connection interrupted: %s", exc)


def run_server(host: str, port: int) -> None:
    """Serve one client at a time on the configured TCP port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen()
        LOGGER.info("Listening on %s:%d", host, server.getsockname()[1])

        while True:
            connection, address = server.accept()
            handle_client(connection, address)


def main() -> None:
    parser = argparse.ArgumentParser(description="TCP server for a controlled lab")
    parser.add_argument("--host", default="127.0.0.1", help="Interface to bind")
    parser.add_argument("--port", type=int, default=9000, help="TCP port")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )
    try:
        run_server(args.host, args.port)
    except KeyboardInterrupt:
        LOGGER.info("Server stopped")
    except OSError as exc:
        LOGGER.error("Server error: %s", exc)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
