import unittest

from src.rst_simulation import (
    CLIENT_IP,
    SERVER_IP,
    build_rst_packet,
    validate_injection_arguments,
)


class InjectionArgumentTests(unittest.TestCase):
    def test_rejects_port_zero(self):
        with self.assertRaises(ValueError):
            validate_injection_arguments(0, 1000)

    def test_rejects_sequence_overflow(self):
        with self.assertRaises(ValueError):
            validate_injection_arguments(1000, 0x1_0000_0000)


class RstPacketTests(unittest.TestCase):
    def test_expected_sequence_is_unchanged(self):
        packet = build_rst_packet(54321, 12345, "expected")
        self.assertEqual(packet[0].src, SERVER_IP)
        self.assertEqual(packet[0].dst, CLIENT_IP)
        self.assertEqual(packet[1].seq, 12345)

    def test_wrong_sequence_wraps_at_uint32(self):
        packet = build_rst_packet(54321, 0xFFFFFFFF, "wrong")
        self.assertEqual(packet[1].seq, 0)


if __name__ == "__main__":
    unittest.main()