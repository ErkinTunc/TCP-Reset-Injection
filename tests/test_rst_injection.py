"""Tests de structure du paquet RST forgé (aucune émission réseau)."""

import unittest

from scapy.layers.inet import IP, TCP

from src.rst_simulation import (
    build_rst_packet,
    validate_injection_arguments,
    CLIENT_IP,
    SERVER_IP,
    SERVER_PORT,
)


class TestInjectionArguments(unittest.TestCase):
    def test_port_bounds(self):
        with self.assertRaises(ValueError):
            validate_injection_arguments(0, 100)
        with self.assertRaises(ValueError):
            validate_injection_arguments(70000, 100)

    def test_sequence_bounds(self):
        with self.assertRaises(ValueError):
            validate_injection_arguments(45000, -1)
        with self.assertRaises(ValueError):
            validate_injection_arguments(45000, 0x1_0000_0000)


class TestRstPacket(unittest.TestCase):
    def test_expected_sequence(self):
        pkt = build_rst_packet(45000, 12345, "expected")
        self.assertEqual(pkt[IP].src, SERVER_IP)
        self.assertEqual(pkt[IP].dst, CLIENT_IP)
        self.assertEqual(pkt[TCP].sport, SERVER_PORT)
        self.assertEqual(pkt[TCP].dport, 45000)
        self.assertEqual(pkt[TCP].flags, "R")
        self.assertEqual(pkt[TCP].seq, 12345)

    def test_wrong_sequence_increments(self):
        pkt = build_rst_packet(45000, 12345, "wrong")
        self.assertEqual(pkt[TCP].seq, 12346)

    def test_wrong_sequence_wraps(self):
        pkt = build_rst_packet(45000, 0xFFFFFFFF, "wrong")
        self.assertEqual(pkt[TCP].seq, 0)


if __name__ == "__main__":
    unittest.main()