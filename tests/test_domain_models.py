import unittest

from studies.primary import operators as funding
from studies.second import operators as registry


class FundingTests(unittest.TestCase):
    def test_hand_optimal_branches(self):
        p = funding.SPEC["parameters"]
        public = {"history": True}
        world = {"effect": 1, "overlap": False, "reuse": True, "fresh": True}
        fixed = funding.resolve(world, funding.decide(public, p, "fixed_source"), p)
        audited = funding.resolve(world, funding.decide(public, p, "priced_audit"), p)
        opposite_world = world | {"overlap": True}
        opposite = funding.resolve(opposite_world, funding.decide(public, p, "priced_audit"), p)
        self.assertEqual((fixed["source"], audited["source"], opposite["source"]), ("reuse", "reuse", "fresh"))
        # In the zero-overlap branch, independent positives give weights .68*.62 and .32*.38.
        self.assertAlmostEqual(audited["probability"], (0.68 * 0.62) / (0.68 * 0.62 + 0.32 * 0.38))
        self.assertTrue(audited["audited"])
        self.assertAlmostEqual(funding.score(world, funding.decide(public, p, "priced_audit"), p)["score"], 0.575)

    def test_unused_source_envelope_does_not_change_resolved_decision(self):
        p = funding.SPEC["parameters"]
        plan = funding.decide({"history": True}, p, "priced_audit")
        world = {"effect": 1, "overlap": False, "reuse": True, "fresh": True}
        resolved = funding.resolve(world, plan, p)
        self.assertEqual(resolved["source"], "reuse")
        unused = "fresh" if resolved["source"] == "reuse" else "reuse"
        self.assertEqual(funding.resolve(world | {unused: not world[unused]}, plan, p), resolved)

    def test_deadline_and_no_peeking(self):
        p = funding.SPEC["parameters"] | {"audit_delay": 3}
        world = funding.generate(3, p)
        public = funding.observe(world, p)
        self.assertEqual(public, {"history": world["history"]})
        self.assertEqual(public, funding.observe(world | {"effect": 987, "shock": 986,
                                                          "overlap": not world["overlap"],
                                                          "reuse": not world["reuse"],
                                                          "fresh": not world["fresh"]}, p))
        self.assertEqual(funding.decide(public, p, "priced_audit"),
                         funding.decide(public, p, "fixed_source"))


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
