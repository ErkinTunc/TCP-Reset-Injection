
"""Local TCP termination regression tests."""

import sys
import unittest

from src.rst_simulation import CloseMode, run_experiment


# ============================================================
# Constants
# ============================================================

# Platform configuration
LINUX_PLATFORM = "linux"
LINUX_REQUIRED_MESSAGE = "Linux SO_LINGER required."

# Test report configuration
GROUP_TITLE = "TCP TERMINATION TESTS"
GROUP_SEPARATOR = "--------------------"
TEST_VERBOSITY = 2


# ============================================================
# TCP Termination Tests
# ============================================================

class TCPConnectionTests(unittest.TestCase):
    """Test graceful and abortive TCP connection termination."""

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()

        print(
            f"\n{GROUP_SEPARATOR} "
            f"{GROUP_TITLE} "
            f"{GROUP_SEPARATOR}",
            file=sys.stderr,
            flush=True,
        )

    def test_graceful_close(self) -> None:
        """Should terminate the TCP connection gracefully using FIN."""
        expected_mode = CloseMode.FIN

        observed_mode = run_experiment(expected_mode)

        self.assertIs(observed_mode, expected_mode)

    @unittest.skipUnless(
        sys.platform.startswith(LINUX_PLATFORM),
        LINUX_REQUIRED_MESSAGE,
    )
    def test_abortive_close(self) -> None:
        """Should terminate the TCP connection abruptly using RST."""
        expected_mode = CloseMode.RST

        observed_mode = run_experiment(expected_mode)

        self.assertIs(observed_mode, expected_mode)


if __name__ == "__main__":
    unittest.main(verbosity=TEST_VERBOSITY)
