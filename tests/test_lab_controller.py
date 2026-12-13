
"""Unit tests for local process management and SSH reporting."""

import queue
import subprocess
import sys
import unittest

from pathlib import Path
from unittest.mock import Mock, patch

from src.ui.lab_controller import LabController


# ============================================================
# Constants
# ============================================================

# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Network configuration
HOST = "127.0.0.1"
PORT = 9000
INTERVAL_SECONDS = 1.0

# Process configuration
SERVER_PROCESS = "server"
CLIENT_PROCESS = "client"
DEMO_PROCESS = "fin-rst"
PROCESS_STOP_TIMEOUT_SECONDS = 3

# Script names
SERVER_SCRIPT = "tcp_server.py"
CLIENT_SCRIPT = "tcp_client.py"
SIMULATION_SCRIPT = "rst_simulation.py"
MISSING_SCRIPT = "nonexistent.py"

# Command-line arguments
HOST_OPTION = "--host"
PORT_OPTION = "--port"
INTERVAL_OPTION = "--interval"
MODE_OPTION = "--mode"

# Simulation modes
FIN_MODE = "fin"
BOTH_MODE = "both"

PLATFORM_MODES = {
    "linux": BOTH_MODE,
    "win32": FIN_MODE,
    "darwin": FIN_MODE,
}

# SSH configuration
SSH_TARGET = "student@localhost"
SSH_COMMAND = "ssh"
SSH_FAILURE_CODE = 255
SSH_FAILURE_MESSAGE = "Connection refused"

# Expected messages
SAMPLE_MESSAGE = "Test message"
MISSING_SCRIPT_MESSAGE = "Script introuvable"
DUPLICATE_PROCESS_MESSAGE = "Déjà en cours"
INACTIVE_PROCESS_MESSAGE = "Aucun processus actif"
SSH_ERROR_MESSAGE = "échec"

# Test report configuration
GROUP_SEPARATOR = "--------------------"
TEST_VERBOSITY = 2


# ============================================================
# Shared Test Configuration
# ============================================================

class ControllerTestCase(unittest.TestCase):
    """Provide shared configuration for controller tests."""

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

    def setUp(self) -> None:
        self.events: queue.Queue[str] = queue.Queue()

        self.controller = LabController(
            project_root=PROJECT_ROOT,
            event_queue=self.events,
        )

    @staticmethod
    def create_running_process() -> Mock:
        """Create a mock representing an active process."""
        process = Mock(spec=subprocess.Popen)
        process.poll.return_value = None

        return process


# ============================================================
# Event Queue Tests
# ============================================================

class EventQueueTests(ControllerTestCase):
    """Test communication between the controller and the GUI."""

    GROUP_TITLE = "EVENT QUEUE TESTS"

    def test_emits_message_to_event_queue(self) -> None:
        """Should forward messages to the GUI event queue."""

        self.controller.emit(SAMPLE_MESSAGE)

        self.assertEqual(
            self.events.get_nowait(),
            SAMPLE_MESSAGE,
        )


# ============================================================
# Local Process Configuration Tests
# ============================================================

class LocalProcessConfigurationTests(ControllerTestCase):
    """Test local process configuration and arguments."""

    GROUP_TITLE = "PROCESS CONFIGURATION TESTS"

    def test_starts_local_server_with_correct_arguments(self) -> None:
        """Should configure the server with correct arguments."""
        expected_args = [
            HOST_OPTION, HOST,
            PORT_OPTION, str(PORT),
        ]

        with patch.object(self.controller, "start_local") as start:
            self.controller.start_local_server(HOST, PORT)

        start.assert_called_once_with(
            SERVER_PROCESS,
            SERVER_SCRIPT,
            expected_args,
        )

    def test_starts_local_client_with_correct_arguments(self) -> None:
        """Should configure the client with correct arguments."""
        expected_args = [
            HOST_OPTION, HOST,
            PORT_OPTION, str(PORT),
            INTERVAL_OPTION, str(INTERVAL_SECONDS),
        ]

        with patch.object(self.controller, "start_local") as start:
            self.controller.start_local_client(
                HOST,
                PORT,
                INTERVAL_SECONDS,
            )

        start.assert_called_once_with(
            CLIENT_PROCESS,
            CLIENT_SCRIPT,
            expected_args,
        )

    def test_local_demo_uses_existing_simulation_script(self) -> None:
        """Should select the appropriate simulation mode for each OS."""

        for platform, expected_mode in PLATFORM_MODES.items():
            with self.subTest(platform=platform):
                expected_args = [
                    MODE_OPTION,
                    expected_mode,
                ]

                with (
                    patch.object(sys, "platform", platform),
                    patch.object(
                        self.controller,
                        "start_local",
                    ) as start,
                ):
                    self.controller.run_local_fin_rst()

                start.assert_called_once_with(
                    DEMO_PROCESS,
                    SIMULATION_SCRIPT,
                    expected_args,
                )


# ============================================================
# Local Process Lifecycle Tests
# ============================================================

class LocalProcessLifecycleTests(ControllerTestCase):
    """Test local process creation and termination."""

    GROUP_TITLE = "PROCESS LIFECYCLE TESTS"

    def test_rejects_missing_script(self) -> None:
        """Should reject a script that does not exist."""

        with patch.object(subprocess, "Popen") as popen:
            self.controller.start_local(
                SERVER_PROCESS,
                MISSING_SCRIPT,
                [],
            )

        popen.assert_not_called()

        self.assertIn(
            MISSING_SCRIPT_MESSAGE,
            self.events.get_nowait(),
        )

    def test_prevents_duplicate_process(self) -> None:
        """Should prevent starting an already running process."""
        process = self.create_running_process()

        self.controller.processes[SERVER_PROCESS] = process

        with patch.object(subprocess, "Popen") as popen:
            self.controller.start_local(
                SERVER_PROCESS,
                SERVER_SCRIPT,
                [],
            )

        popen.assert_not_called()

        self.assertIn(
            DUPLICATE_PROCESS_MESSAGE,
            self.events.get_nowait(),
        )

    def test_stops_running_process(self) -> None:
        """Should terminate an active process."""
        process = self.create_running_process()

        self.controller.processes[SERVER_PROCESS] = process

        self.controller.stop_local(SERVER_PROCESS)

        process.terminate.assert_called_once()

        process.wait.assert_called_once_with(
            timeout=PROCESS_STOP_TIMEOUT_SECONDS,
        )

    def test_stopping_inactive_process_is_safe(self) -> None:
        """Should safely handle stopping an inactive process."""

        self.controller.stop_local(SERVER_PROCESS)

        self.assertIn(
            INACTIVE_PROCESS_MESSAGE,
            self.events.get_nowait(),
        )

    def test_stop_all_stops_server_and_client(self) -> None:
        """Should terminate both server and client processes."""
        server = self.create_running_process()
        client = self.create_running_process()

        self.controller.processes.update({
            SERVER_PROCESS: server,
            CLIENT_PROCESS: client,
        })

        self.controller.stop_all_local()

        server.terminate.assert_called_once()
        client.terminate.assert_called_once()


# ============================================================
# SSH Reporting Tests
# ============================================================

class SSHReportingTests(ControllerTestCase):
    """Test SSH command result reporting."""

    GROUP_TITLE = "SSH REPORTING TESTS"

    def test_reports_ssh_failure(self) -> None:
        """Should report connection errors to the GUI."""
        failed_result = subprocess.CompletedProcess(
            args=[SSH_COMMAND],
            returncode=SSH_FAILURE_CODE,
            stdout="",
            stderr=SSH_FAILURE_MESSAGE,
        )

        with patch.object(
            self.controller,
            "_remote_command",
            return_value=failed_result,
        ):
            self.controller.remote_test(SSH_TARGET)

        error_message = self.events.get_nowait()
        status_message = self.events.get_nowait()

        self.assertIn(
            SSH_FAILURE_MESSAGE,
            error_message,
        )

        self.assertIn(
            SSH_ERROR_MESSAGE,
            status_message,
        )


if __name__ == "__main__":
    unittest.main(verbosity=TEST_VERBOSITY)
