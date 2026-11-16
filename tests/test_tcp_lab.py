"""TCP client/server regression tests.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import socket
import threading
import unittest
from unittest.mock import patch

from src import tcp_client, tcp_server

TIMEOUT_SECONDS = 2
HOST = "127.0.0.1"


class ServerProtocolTests(unittest.TestCase):
    """Test TCP message handling without opening a network port."""

    def setUp(self) -> None:
        self.client_socket, server_socket = socket.socketpair()
        self.client_socket.settimeout(TIMEOUT_SECONDS)
        self.reader = self.client_socket.makefile("rb")
        self.server_thread = threading.Thread(
            target=tcp_server.handle_client,
            args=(server_socket, ("local", 0)),
            daemon=True,
        )
        self.server_thread.start()

    def tearDown(self) -> None:
        # Unblock the server if it is still waiting for a message.
        try:
            self.client_socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass  # The socket may already be disconnected.

        self.reader.close()
        self.client_socket.close()
        self.server_thread.join(timeout=TIMEOUT_SECONDS)
        self.assertFalse(self.server_thread.is_alive(), "Server thread did not stop")

    def test_acknowledges_message(self) -> None:
        self.client_socket.sendall(b"PING 1\n")
        self.assertEqual(self.reader.readline(), b"ACK PING 1\n")

    def test_handles_multiple_messages_on_one_connection(self) -> None:
        self.client_socket.sendall(b"PING 1\nPING 2\n")
        self.assertEqual(self.reader.readline(), b"ACK PING 1\n")
        self.assertEqual(self.reader.readline(), b"ACK PING 2\n")

    def test_accepts_utf8(self) -> None:
        message = "bonjour réseau\n".encode("utf-8")
        self.client_socket.sendall(message)
        self.assertEqual(self.reader.readline(), b"ACK " + message)

    def test_accepts_maximum_message_size(self) -> None:
        message = b"x" * (tcp_server.MAX_MESSAGE_SIZE - 1) + b"\n"
        self.client_socket.sendall(message)
        self.assertEqual(self.reader.readline(), b"ACK " + message)

    def test_rejects_invalid_utf8(self) -> None:
        with self.assertLogs(tcp_server.LOGGER, level="WARNING") as logs:
            self.client_socket.sendall(b"\xff\n")
            self.assertEqual(self.reader.readline(), b"")
        self.assertIn("invalid UTF-8", logs.output[0])

    def test_rejects_oversized_message(self) -> None:
        message = b"x" * tcp_server.MAX_MESSAGE_SIZE + b"\n"
        with self.assertLogs(tcp_server.LOGGER, level="WARNING") as logs:
            self.client_socket.sendall(message)
            self.assertEqual(self.reader.readline(), b"")
        self.assertIn("Invalid message frame", logs.output[0])

    def test_rejects_incomplete_message(self) -> None:
        with self.assertLogs(tcp_server.LOGGER, level="WARNING") as logs:
            self.client_socket.sendall(b"unterminated")
            self.client_socket.shutdown(socket.SHUT_WR)
            self.assertEqual(self.reader.readline(), b"")
        self.assertIn("Invalid message frame", logs.output[0])

    def test_handles_normal_disconnect(self) -> None:
        with self.assertLogs(tcp_server.LOGGER, level="INFO") as logs:
            self.client_socket.shutdown(socket.SHUT_WR)
            self.assertEqual(self.reader.readline(), b"")
        self.assertTrue(
            any("disconnected normally" in entry for entry in logs.output)
        )


class ClientServerIntegrationTests(unittest.TestCase):
    """Test the real client and server over localhost TCP."""

    def test_client_receives_server_ack(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind((HOST, 0))  # Let the OS select an available port.
            listener.listen(1)
            listener.settimeout(TIMEOUT_SECONDS)
            port = listener.getsockname()[1]
            server_errors = []

            def serve_once() -> None:
                try:
                    connection, address = listener.accept()
                    tcp_server.handle_client(connection, address)
                except Exception as exc:
                    server_errors.append(exc)

            server_thread = threading.Thread(target=serve_once, daemon=True)
            server_thread.start()

            # The client normally runs forever. Stop at its first sleep,
            # after receiving the first reply, just like pressing Ctrl+C.
            with patch.object(tcp_client.time, "sleep", side_effect=KeyboardInterrupt):
                with self.assertLogs(tcp_client.LOGGER, level="INFO") as logs:
                    with self.assertRaises(KeyboardInterrupt):
                        tcp_client.run_client(HOST, port, interval=0.01)

            server_thread.join(timeout=TIMEOUT_SECONDS)
            self.assertFalse(server_thread.is_alive(), "TCP server thread did not stop")
            self.assertEqual(server_errors, [])
            self.assertTrue(
                any("Received: ACK PING 1" in entry for entry in logs.output)
            )


if __name__ == "__main__":
    unittest.main()
