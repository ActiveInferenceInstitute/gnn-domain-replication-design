"""Keep historical evidence and verify the preprint metadata at release."""

from pathlib import Path
import hashlib
import json
import re
import sys
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT / "packages"), str(ROOT)]
from gnn_research import test_publication as previous
from scripts.number_equations import prepare


class PublicationTests(previous.PublicationTests):
    def test_unreleased_author_metadata(self):
        """Compare the historical reservation with the final DOI and byline."""
        r = json.loads((ROOT / "docs/manuscript/reservation.json").read_bytes())
        self.assertFalse(r["submitted"])
        self.assertEqual(r["file_count"], 0)
        self.assertEqual(
            r["title"], json.loads((ROOT / "evidence/pilot.json").read_bytes())["title"]
        )
        self.assertEqual(r["doi"], "10.5281/zenodo." + str(r["deposition_id"]))
        self.assertEqual(
            r["doi"], json.loads((ROOT / "publication.json").read_bytes())["doi"]
        )
        text = (ROOT / "docs/manuscript/config.yaml").read_text()
        for line in [
            "email: daniel@activeinference.institute",
            "orcid: 0000-0001-6232-9096",
            "release_status: published",
            "doi: " + r["doi"],
        ]:
            self.assertIn(line, text)
        self.assertNotIn("(reserved)", text)
        self.assertNotIn("doi_status:", text)

    def test_citation(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        x = json.loads((ROOT / "publication.json").read_bytes())
        self.assertEqual(project["version"], x["version"])
        for key in ["doi", "version", "title"]:
            self.assertIn(x[key], (ROOT / "CITATION.cff").read_text())
        self.assertEqual(
            (ROOT / "README.md").read_text().splitlines()[0], "# " + x["title"]
        )

    def test_sensitivity_bindings(self):
        data = json.loads((ROOT / "data/measurements.json").read_bytes())
        self.assertIn("exploratory/margins.json", data["exploratory_sources"])
        for k, v in data["exploratory_sources"].items():
            self.assertEqual(
                hashlib.sha256((ROOT / k).read_bytes()).hexdigest(), v["sha256"]
            )
            self.assertEqual(json.loads((ROOT / k).read_bytes()), v["data"])
        if (ROOT / "domain.json").exists():
            for k in ("primary", "second"):
                x = json.loads((ROOT / "exploratory" / (k + ".json")).read_bytes())
                old = json.loads(
                    (ROOT / "evidence" / ("public-" + k + ".json")).read_bytes()
                )
                self.assertEqual(x["labels"], old["labels"])
                self.assertTrue(x["exploratory"])
                self.assertFalse(x["smoke"])
                self.assertEqual(x["n"], 512)
                self.assertEqual(len(x["levels"]) * 2, len(x["cells"]))
                for i, name in ((0, "stress"), (len(x["levels"]) - 1, "restored")):
                    self.assertEqual(
                        x["cells"][i]["gain"], old["phases"][name]["summary"]["gain"]
                    )

    def test_component_bindings(self):
        for p, h in json.loads((ROOT / "publication.json").read_bytes())[
            "components"
        ].items():
            self.assertEqual(hashlib.sha256((ROOT / p).read_bytes()).hexdigest(), h, p)


    def test_formal_blocks_are_portable_numbered_and_referenced(self):
        chapters = {
            path.name: path.read_text()
            for path in sorted((ROOT / "docs/manuscript").glob("0*.md"))
        }
        block_pattern = re.compile(
            r"^::: \{#((?:def|prop|thm|lem|cor|rem|ax|claim|ex):[\w-]+)\s+"
            r"\.(definition|proposition|theorem|lemma|corollary|remark|axiom|claim|example)"
            r"(?:\s+title=\"([^\"]+)\")?[^}]*\}\s*$",
            re.M,
        )
        stripped = {}
        for name, text in chapters.items():
            lines = text.splitlines()
            opening = [line for line in lines if line.startswith(":::") and line.strip() != ":::"]
            closing = [line for line in lines if line.strip() == ":::"]
            self.assertEqual(len(opening), len(closing), name)
            self.assertEqual(len(opening), len(block_pattern.findall(text)), name)
            stripped[name] = text
        labels = []
        for name, text in stripped.items():
            for match in block_pattern.finditer(text):
                label, kind, title = match.groups()
                self.assertTrue(title and title.strip(), label)
                labels.append(label)
        self.assertEqual(len(labels), len(set(labels)))
        self.assertGreaterEqual(len(labels), 9)
        for label in (
            "def:information-boundary",
            "def:paired-gain",
            "prop:missing-evidence-sign",
            "ex:registry-sensitivity-reversal",
        ):
            self.assertIn(label, labels)
        body = "\n".join(chapters.values())
        for label in labels:
            self.assertIn(f"[@{label}]", body, label)
        hand_numbered = re.compile(
            r"\b(?:Definition|Proposition|Theorem|Lemma|Corollary|Remark|Axiom|Claim|Example)\s+\d+"
        )
        for name, text in chapters.items():
            found = hand_numbered.findall(text)
            self.assertFalse(found, (name, found))
        keys = prepare()
        self.assertEqual(len(keys), len(set(keys)))
        for key in keys:
            self.assertIn(f"[@eq:{key}]", body, key)
        self.assertEqual(body.count("$$"), 2 * len(keys))

    def test_figure_registry_citations_cover_and_alt_text(self):
        paper = ROOT / "docs/manuscript"
        registry = json.loads((paper / "figures/figure_registry.json").read_text())
        rows = registry["figures"]
        labels = [row["label"] for row in rows]
        self.assertEqual(
            set(labels),
            {
                "fig:panel1", "fig:panel2", "fig:panel3", "fig:panel4",
                "fig:panel5", "fig:panel6", "fig:panel7",
                "fig:design", "fig:sensitivity", "fig:evidence", "fig:paired",
            },
        )
        self.assertEqual(len(labels), len(set(labels)))
        chapters = {
            path.name: path.read_text()
            for path in sorted(paper.glob("0*.md"))
        }
        body = "\n".join(chapters.values())
        self.assertNotIn("placeholder", body.lower())
        self.assertNotRegex(body, r"\[@(?:fig|tbl):")
        for table in re.findall(r"\{#(tbl:[\w-]+)\}", body):
            self.assertIn(f"[-@{table}]", body, table)
        for row in rows:
            label = row["label"]
            self.assertTrue(row["caption"].strip(), label)
            alt = row["metadata"]["alt_text"]
            self.assertTrue(alt.strip(), label)
            self.assertNotIn("placeholder", alt.lower())
            self.assertIn(f"{{#{label} ", body, label)
            self.assertIn(f"[-@{label}]", body, label)
            self.assertTrue((paper / "figures" / row["filename"]).is_file(), label)
            self.assertGreater((paper / "figures" / row["filename"]).stat().st_size, 3000, label)
        cover = json.loads((ROOT / "publication.json").read_text())
        config_text = (paper / "config.yaml").read_text()
        alt_match = re.search(r"^\s+alt:\s+(.+)$", config_text, re.M)
        self.assertIsNotNone(alt_match)
        self.assertEqual(alt_match.group(1).strip(), cover["alt"])
        self.assertGreater(len(cover["alt"]), 120)
        self.assertTrue((paper / "figures/cover.png").is_file())
        self.assertGreater((paper / "figures/cover.png").stat().st_size, 30000)
        for name, text in chapters.items():
            lines = [line for line in text.splitlines() if "](figures/" in line]
            for line in lines:
                match = re.search(r"\{#(fig:[\w-]+) ", line)
                self.assertIsNotNone(match, (name, line[:60]))
                self.assertIn(match.group(1), labels)


if __name__ == "__main__":
    unittest.main()
