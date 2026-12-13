
"""TCP client/server regression and integration tests."""

import socket
import sys
import threading
import unittest

from unittest.mock import patch

from src import tcp_client, tcp_server


# ============================================================
# Constants
# ============================================================

# Network configuration
HOST = "127.0.0.1"
TIMEOUT_SECONDS = 2
EPHEMERAL_PORT = 0
LISTEN_BACKLOG = 1
CLIENT_INTERVAL_SECONDS = 0.01
LOCAL_PEER_ADDRESS = ("local", EPHEMERAL_PORT)

# Protocol configuration
ENCODING = "utf-8"
LINE_TERMINATOR = b"\n"
ACK_PREFIX = b"ACK "
END_OF_STREAM = b""
MESSAGE_FILLER = b"x"

# Test messages
FIRST_MESSAGE = b"PING 1\n"
SECOND_MESSAGE = b"PING 2\n"

FIRST_ACK = b"ACK PING 1\n"
SECOND_ACK = b"ACK PING 2\n"

UTF8_MESSAGE = "bonjour réseau\n".encode(ENCODING)
INVALID_UTF8_MESSAGE = b"\xff\n"
INCOMPLETE_MESSAGE = b"unterminated"

# Logging configuration
INFO_LEVEL = "INFO"
WARNING_LEVEL = "WARNING"

# Expected log messages
INVALID_UTF8_LOG = "invalid UTF-8"
INVALID_FRAME_LOG = "Invalid message frame"
NORMAL_DISCONNECT_LOG = "disconnected normally"
ACK_RECEIVED_LOG = "Received: ACK PING 1"

# Assertion messages
SERVER_THREAD_ERROR = "Server thread did not stop"

# Test report configuration
GROUP_SEPARATOR = "--------------------"
TEST_VERBOSITY = 2


# ============================================================
# Shared Test Configuration
# ============================================================

class GroupedTestCase(unittest.TestCase):
    """Provide formatted group headers for test execution."""

    GROUP_TITLE: str

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()

        print(
            f"\n{GROUP_SEPARATOR} "
            f"{cls.GROUP_TITLE} "
            f"{GROUP_SEPARATOR}",
            file=sys.stderr,
            flush=True,
        )


# ============================================================
# Shared Server Test Configuration
# ============================================================

class ServerTestCase(GroupedTestCase):
    """Provide an isolated socket pair for server tests."""

    def setUp(self) -> None:
        self.client_socket, server_socket = socket.socketpair()

        self.client_socket.settimeout(TIMEOUT_SECONDS)
        self.reader = self.client_socket.makefile("rb")

        self.server_thread = threading.Thread(
            target=tcp_server.handle_client,
            args=(server_socket, LOCAL_PEER_ADDRESS),
            daemon=True,
        )

        self.server_thread.start()

    def tearDown(self) -> None:
        self.close_client_connection()

        self.server_thread.join(
            timeout=TIMEOUT_SECONDS,
        )

        self.assertFalse(
            self.server_thread.is_alive(),
            SERVER_THREAD_ERROR,
        )

    def close_client_connection(self) -> None:
        """Release client resources and unblock the server."""
        try:
            self.client_socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        finally:
            self.reader.close()
            self.client_socket.close()


# ============================================================
# Server Protocol Tests
# ============================================================

class ServerProtocolTests(ServerTestCase):
    """Test normal TCP application protocol behavior."""

    GROUP_TITLE = "SERVER PROTOCOL TESTS"

    def test_acknowledges_message(self) -> None:
        """Should acknowledge a valid client message."""

        self.client_socket.sendall(FIRST_MESSAGE)

        self.assertEqual(
            self.reader.readline(),
            FIRST_ACK,
        )

    def test_handles_multiple_messages_on_one_connection(self) -> None:
        """Should acknowledge multiple messages on one connection."""
        messages = FIRST_MESSAGE + SECOND_MESSAGE

        self.client_socket.sendall(messages)

        self.assertEqual(
            self.reader.readline(),
            FIRST_ACK,
        )
        self.assertEqual(
            self.reader.readline(),
            SECOND_ACK,
        )

    def test_accepts_utf8(self) -> None:
        """Should accept valid UTF-8 encoded messages."""

        self.client_socket.sendall(UTF8_MESSAGE)

        self.assertEqual(
            self.reader.readline(),
            ACK_PREFIX + UTF8_MESSAGE,
        )

    def test_handles_normal_disconnect(self) -> None:
        """Should handle a normal client disconnection."""

        with self.assertLogs(
            tcp_server.LOGGER,
            level=INFO_LEVEL,
        ) as logs:
            self.client_socket.shutdown(socket.SHUT_WR)

            self.assertEqual(
                self.reader.readline(),
                END_OF_STREAM,
            )

        self.assertTrue(
            any(
                NORMAL_DISCONNECT_LOG in entry
                for entry in logs.output
            )
        )


# ============================================================
# Server Validation Tests
# ============================================================

class ServerValidationTests(ServerTestCase):
    """Test message validation and boundary conditions."""

    GROUP_TITLE = "SERVER VALIDATION TESTS"

    def test_accepts_maximum_message_size(self) -> None:
        """Should accept messages at the maximum allowed size."""
        payload_size = (
            tcp_server.MAX_MESSAGE_SIZE
            - len(LINE_TERMINATOR)
        )

        message = (
            MESSAGE_FILLER * payload_size
            + LINE_TERMINATOR
        )

        self.client_socket.sendall(message)

        self.assertEqual(
            self.reader.readline(),
            ACK_PREFIX + message,
        )

    def test_rejects_invalid_utf8(self) -> None:
        """Should reject invalid UTF-8 encoded messages."""

        with self.assertLogs(
            tcp_server.LOGGER,
            level=WARNING_LEVEL,
        ) as logs:
            self.client_socket.sendall(INVALID_UTF8_MESSAGE)

            self.assertEqual(
                self.reader.readline(),
                END_OF_STREAM,
            )

        self.assertIn(
            INVALID_UTF8_LOG,
            "\n".join(logs.output),
        )

    def test_rejects_oversized_message(self) -> None:
        """Should reject messages exceeding the maximum size."""
        message = (
            MESSAGE_FILLER * tcp_server.MAX_MESSAGE_SIZE
            + LINE_TERMINATOR
        )

        with self.assertLogs(
            tcp_server.LOGGER,
            level=WARNING_LEVEL,
        ) as logs:
            self.client_socket.sendall(message)

            self.assertEqual(
                self.reader.readline(),
                END_OF_STREAM,
            )

        self.assertIn(
            INVALID_FRAME_LOG,
            "\n".join(logs.output),
        )

    def test_rejects_incomplete_message(self) -> None:
        """Should reject messages without a line terminator."""

        with self.assertLogs(
            tcp_server.LOGGER,
            level=WARNING_LEVEL,
        ) as logs:
            self.client_socket.sendall(INCOMPLETE_MESSAGE)
            self.client_socket.shutdown(socket.SHUT_WR)

            self.assertEqual(
                self.reader.readline(),
                END_OF_STREAM,
            )

        self.assertIn(
            INVALID_FRAME_LOG,
            "\n".join(logs.output),
        )


# ============================================================
# Client/Server Integration Tests
# ============================================================

class ClientServerIntegrationTests(GroupedTestCase):
    """Test real TCP communication over localhost."""

    GROUP_TITLE = "CLIENT SERVER INTEGRATION TESTS"

    def test_client_receives_server_ack(self) -> None:
        """Should receive an acknowledgement from a real TCP server."""
        server_errors: list[Exception] = []

        with socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM,
        ) as listener:
            listener.bind((HOST, EPHEMERAL_PORT))
            listener.listen(LISTEN_BACKLOG)
            listener.settimeout(TIMEOUT_SECONDS)

            _, port = listener.getsockname()

            def serve_once() -> None:
                try:
                    connection, address = listener.accept()
                    tcp_server.handle_client(connection, address)
                except Exception as error:
                    server_errors.append(error)

            server_thread = threading.Thread(
                target=serve_once,
                daemon=True,
            )

            server_thread.start()

            try:
                # Stop the continuous client after its first reply.
                with (
                    patch.object(
                        tcp_client.time,
                        "sleep",
                        side_effect=KeyboardInterrupt,
                    ),
                    self.assertLogs(
                        tcp_client.LOGGER,
                        level=INFO_LEVEL,
                    ) as logs,
                    self.assertRaises(KeyboardInterrupt),
                ):
                    tcp_client.run_client(
                        HOST,
                        port,
                        interval=CLIENT_INTERVAL_SECONDS,
                    )
            finally:
                server_thread.join(
                    timeout=TIMEOUT_SECONDS,
                )

            self.assertFalse(
                server_thread.is_alive(),
                SERVER_THREAD_ERROR,
            )

            self.assertEqual(server_errors, [])

            self.assertTrue(
                any(
                    ACK_RECEIVED_LOG in entry
                    for entry in logs.output
                )
            )


if __name__ == "__main__":
    unittest.main(verbosity=TEST_VERBOSITY)
