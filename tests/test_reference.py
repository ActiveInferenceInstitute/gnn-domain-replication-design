import json
from pathlib import Path
import tempfile
import unittest

import reference as ref


class TestControl(unittest.TestCase):
    def test_reference(self):
        expected = json.loads((ref.ROOT / "tests/expected.json").read_text())
        self.assertEqual(ref.run(), expected)

    def test_stale_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "models").mkdir()
            (root / "models/record.json").write_bytes((ref.ROOT / "models/record.json").read_bytes())
            (root / "models/reference.gnn.md").write_text("changed")
            with self.assertRaisesRegex(ValueError, "Stale"):
                ref.read_model(root)

    def test_invalid_probability(self):
        with self.assertRaises(ValueError):
            ref.compute(dict(ref.read_model()["parameters"], prior_yes=1.1))

    def test_copy_and_stop(self):
        p = ref.read_model()["parameters"]
        self.assertAlmostEqual(ref.evaluate(p, 1)["actions"]["repeat"]["gain"], 0)
        self.assertEqual(ref.evaluate(dict(p, repeat_cost=2, fresh_cost=2), 0)["choice"], "stop")
