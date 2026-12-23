"""Compatibility entry point for gnn_research.test_integration with upgraded figure count."""

from pathlib import Path
from struct import unpack
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]
from gnn_research import test_integration as previous


class PublicationIntegration(previous.PublicationIntegration):
    def test_all_registered_images(self):
        root = base
        for f in (root / "docs/manuscript/figures").glob("*.png"):
            png = f.read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            w, h = unpack(">II", png[16:24])
            self.assertGreaterEqual(w, 1800)
            self.assertGreaterEqual(h, 650)
        self.assertEqual(
            len(list((root / "docs/manuscript/figures").glob("*.png"))),
            12 if (root / "domain.json").exists() else 8,
        )


if __name__ == "__main__":
    unittest.main()
