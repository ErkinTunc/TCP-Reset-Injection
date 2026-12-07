"""Local TCP termination regression tests."""

import sys
import unittest

from src.rst_simulation import CloseMode, run_experiment


class TCPConnectionTests(unittest.TestCase):

    def test_graceful_close(self) -> None:
        observed = run_experiment(CloseMode.FIN)
        self.assertIs(observed, CloseMode.FIN)

    # Abortive close relies on Linux-specific SO_LINGER behavior.
    @unittest.skipUnless(
        sys.platform.startswith("linux"),
        "Linux SO_LINGER required.",
    )
    def test_abortive_close(self) -> None:
        observed = run_experiment(CloseMode.RST)
        self.assertIs(observed, CloseMode.RST)


if __name__ == "__main__":
    unittest.main()