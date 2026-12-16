import unittest

from studies.primary import operators as funding
from studies.second import operators as registry


class FundingTests(unittest.TestCase):
    def test_hand_optimal_branches(self):
        p = funding.SPEC["parameters"]
        public = dict(history=True, releases={"reuse": True, "fresh": True}, audit_release=False)
        fixed = funding.decide(public, p, "fixed_source")
        audited = funding.decide(public, p, "priced_audit")
        opposite = funding.decide(public | {"audit_release": True}, p, "priced_audit")
        self.assertEqual((fixed["source"], audited["source"], opposite["source"]), ("reuse", "reuse", "fresh"))
        # In the zero-overlap branch, independent positives give weights .68*.62 and .32*.38.
        self.assertAlmostEqual(audited["probability"], (0.68 * 0.62) / (0.68 * 0.62 + 0.32 * 0.38))
        self.assertAlmostEqual(funding.score({"effect": 1}, audited, p)["score"], 0.575)

    def test_deadline_and_no_peeking(self):
        p = funding.SPEC["parameters"] | {"audit_delay": 3}
        world = funding.generate(3, p)
        public = funding.observe(world, p)
        self.assertEqual(public, funding.observe(world | {"effect": 987, "shock": 986}, p))
        public = public | {"audit_release": None}
        self.assertEqual(funding.decide(public, p, "priced_audit"), funding.decide(public, p, "fixed_source"))


class RegistryTests(unittest.TestCase):
    def test_unreported_site_likelihood(self):
        p = registry.SPEC["parameters"] | {"signal": 0.25, "publish_positive": 1.0,
                                           "policy_publish_negative": 0.0}
        obs = {"registry": [[0, None]]}
        decision = registry.decide(obs, p, "registry_likelihood")
        # At these rates missing is precisely a negative, with likelihoods 1/4 and 3/4.
        self.assertEqual(decision, {"probability": 0.25, "deploy": False})
        self.assertEqual(registry.score({"effect": -1}, decision, p)["recovery"], 0.0625)

    def test_hidden_outcome_and_equal_disclosure(self):
        world = {"effect": -1, "sites": [{"track": 0, "positive": True, "reported": False}]}
        p = registry.SPEC["parameters"] | registry.SPEC["settings"]["mechanism"]
        public = registry.observe(world, p)
        self.assertEqual(public, {"registry": [[0, None]]})
        self.assertEqual(registry.decide(public, p, "available_site_only"),
                         registry.decide(public, p, "registry_likelihood"))
