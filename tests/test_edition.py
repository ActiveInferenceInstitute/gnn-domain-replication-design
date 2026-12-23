"""Compatibility entry point for gnn_research.test_edition with upgraded presentation checks."""

from pathlib import Path
import json
import math
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]
from gnn_research import test_edition as previous

ROOT = base
PAPER = ROOT / "docs/manuscript"


def png_header(path: Path) -> tuple[int, int, int]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise AssertionError(f"Not a PNG: {path}")
    return (
        int.from_bytes(data[16:20], "big"),
        int.from_bytes(data[20:24], "big"),
        data[25],
    )


class ManuscriptTests(previous.ManuscriptTests):
    def test_publication_inputs(self) -> None:
        pilot = json.loads((ROOT / "evidence/pilot.json").read_text())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_text())["figures"]
        from gnn_research.publication import comparison

        held = comparison(json.loads((ROOT / "evidence/generative.json").read_bytes()))
        paired_rows = [row for row in rows if row["label"] == "fig:paired"]
        self.assertEqual(len(paired_rows), 1)
        paired = paired_rows[0]
        self.assertEqual(paired["filename"], "paired.png")
        text = (PAPER / "04_discussion.md").read_text()
        for field in (paired["label"], paired["caption"], paired["metadata"]["alt_text"]):
            self.assertIn(field, text)
        self.assertIn("@fig:paired", text)
        panel_rows = [row for row in rows if row["label"] != "fig:paired"]
        expected_panels = [
            pilot["panels"][0],
            pilot["panels"][1],
            pilot["panels"][2],
            pilot["panels"][3],
            json.loads((ROOT / "evidence/robustness.json").read_text())["panel"],
            json.loads((ROOT / "evidence/extension.json").read_text())["plot"],
            held,
        ]
        self.assertEqual(len(pilot["panels"]), 4)
        self.assertEqual(len(panel_rows), len(expected_panels) + 3)
        for i, (panel, row) in enumerate(zip(expected_panels, panel_rows[:len(expected_panels)], strict=True), 1):
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(panel["values"])
            self.assertTrue(
                all(
                    type(n) in (int, float) and math.isfinite(n)
                    for n in panel["values"]
                )
            )
            self.assertEqual(row["label"], f"fig:panel{i}")
            self.assertIn(panel["caption"].strip().replace("\n", " "), row["caption"])
            self.assertGreater(
                (PAPER / "figures" / row["filename"]).stat().st_size, 3000
            )
            chapter = (
                PAPER / ("00" + chr(96 + i) + "_plate.md" if i < 5 else "03_results.md" if i < 7 else "05_reproducibility.md")
            ).read_text()
            self.assertIn(row["label"], chapter)
            self.assertIn(row["caption"], chapter)
            self.assertIn(row["metadata"]["alt_text"], chapter)
        new_rows = panel_rows[len(expected_panels):]
        new_by_label = {row["label"]: row for row in new_rows}
        self.assertEqual(set(new_by_label), {"fig:design", "fig:sensitivity", "fig:evidence"})
        chapters = {path.name: path.read_text() for path in sorted(PAPER.glob("[0-9][0-9]_*.md"))}
        self.assertIn("@fig:design", chapters["02_methods.md"])
        self.assertIn("@fig:sensitivity", chapters["03_results.md"])
        self.assertIn("@fig:evidence", chapters["03_results.md"])
        for label, row in new_by_label.items():
            self.assertTrue(row["caption"])
            self.assertTrue(row["metadata"]["alt_text"])
            self.assertEqual(row["generated_by"], "scripts/illustrate.py")
            path = PAPER / "figures" / row["filename"]
            self.assertGreater(path.stat().st_size, 3000)
            width, height, color_type = png_header(path)
            self.assertGreater(width, 1000)
            self.assertGreater(height, 800)
            self.assertEqual(color_type, 2)
        body = "\n".join(chapters.values())
        for label in (f"fig:panel{i}" for i in range(1, 8)):
            self.assertIn(f"[-@{label}]", body, label)
        self.assertTrue((PAPER / "figures/cover.png").is_file())
        width, height, color_type = png_header(PAPER / "figures/cover.png")
        self.assertEqual(color_type, 2)
        self.assertGreaterEqual(width, 1800)


if __name__ == "__main__":
    unittest.main()
