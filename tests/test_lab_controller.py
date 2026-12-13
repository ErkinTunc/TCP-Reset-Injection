
"""Unit tests for local process management and SSH reporting."""

import queue
import subprocess
import sys
import unittest

from pathlib import Path
from unittest.mock import Mock, patch

from src.ui.lab_controller import LabController


PROJECT_ROOT = Path(__file__).resolve().parents[1]
HOST = "127.0.0.1"
PORT = 9000


class LabControllerTests(unittest.TestCase):

    def setUp(self) -> None:
        self.events = queue.Queue()
        self.controller = LabController(
            project_root=PROJECT_ROOT,
            event_queue=self.events,
        )

    def test_emits_message_to_event_queue(self) -> None:
        self.controller.emit("Test message")

        self.assertEqual(
            self.events.get_nowait(),
            "Test message",
        )

    def test_rejects_missing_script(self) -> None:
        with patch("src.ui.lab_controller.subprocess.Popen") as popen:
            self.controller.start_local(
                "test",
                "nonexistent.py",
                [],
            )

        popen.assert_not_called()
        self.assertIn("Script introuvable", self.events.get_nowait())

    def test_starts_local_server_with_correct_arguments(self) -> None:
        with patch.object(self.controller, "start_local") as start:
            self.controller.start_local_server(HOST, PORT)

        start.assert_called_once_with(
            "server",
            "tcp_server.py",
            ["--host", HOST, "--port", str(PORT)],
        )

    def test_starts_local_client_with_correct_arguments(self) -> None:
        with patch.object(self.controller, "start_local") as start:
            self.controller.start_local_client(HOST, PORT, 1.0)

        start.assert_called_once_with(
            "client",
            "tcp_client.py",
            [
                "--host", HOST,
                "--port", str(PORT),
                "--interval", "1.0",
            ],
        )

    def test_prevents_duplicate_process(self) -> None:
        process = Mock()
        process.poll.return_value = None
        self.controller.processes["server"] = process

        with patch("src.ui.lab_controller.subprocess.Popen") as popen:
            self.controller.start_local(
                "server",
                "tcp_server.py",
                [],
            )

        popen.assert_not_called()
        self.assertIn("Déjà en cours", self.events.get_nowait())

    def test_stops_running_process(self) -> None:
        process = Mock()
        process.poll.return_value = None
        self.controller.processes["server"] = process

        self.controller.stop_local("server")

        process.terminate.assert_called_once()
        process.wait.assert_called_once_with(timeout=3)

    def test_stopping_inactive_process_is_safe(self) -> None:
        self.controller.stop_local("server")

        self.assertIn(
            "Aucun processus actif",
            self.events.get_nowait(),
        )

    def test_stop_all_stops_server_and_client(self) -> None:
        server = Mock()
        client = Mock()

        server.poll.return_value = None
        client.poll.return_value = None

        self.controller.processes["server"] = server
        self.controller.processes["client"] = client

        self.controller.stop_all_local()

        server.terminate.assert_called_once()
        client.terminate.assert_called_once()

    def test_local_demo_uses_existing_simulation_script(self) -> None:
        mode = "both" if sys.platform.startswith("linux") else "fin"

        with patch.object(self.controller, "start_local") as start:
            self.controller.run_local_fin_rst()

        start.assert_called_once_with(
            "fin-rst",
            "rst_simulation.py",
            ["--mode", mode],
        )

    def test_reports_ssh_failure(self) -> None:
        result = subprocess.CompletedProcess(
            args=["ssh"],
            returncode=255,
            stdout="",
            stderr="Connection refused",
        )

        with patch.object(
            self.controller,
            "_remote_command",
            return_value=result,
        ):
            self.controller.remote_test("student@localhost")

        self.assertIn("Connection refused", self.events.get_nowait())
        self.assertIn("échec", self.events.get_nowait())


if __name__ == "__main__":
    unittest.main()
