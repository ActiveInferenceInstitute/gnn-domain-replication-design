"""Procurement timing, per-arm disclosure and finite-world policy regression."""

import unittest
from itertools import product
from unittest.mock import patch

from examples.trace import primary_trace
from studies.primary import operators as op
from studies.primary import sequential as seq
from studies.primary import validation


class FundingReleases(unittest.TestCase):
    def setUp(self):
        self.p = op.SPEC["parameters"].copy()
        self.world = dict(effect=1, history=True, overlap=True, reuse=False, fresh=True)

    def test_unpurchased_messages_never_enter_the_arm_input(self):
        self.assertEqual(seq.observe(self.world, self.p), {"history": True})
        arms = primary_trace(self.world, self.p)["arms"]
        self.assertEqual(
            arms["fixed_source"]["observation"], dict(history=True, releases={"reuse": False})
        )
        self.assertEqual(
            arms["priced_audit"]["observation"],
            dict(history=True, audit_release=True, releases={"fresh": True}),
        )
        for arm, change in (
            ("fixed_source", {"overlap": False, "fresh": False}),
            ("priced_audit", {"reuse": True}),
        ):
            altered = self.world | change
            self.assertEqual(seq.observe(altered, self.p), {"history": True})
            self.assertEqual(primary_trace(altered, self.p)["arms"][arm], arms[arm])

    def test_purchase_precedes_audit_result_and_report_precedes_deployment(self):
        with patch.object(seq, "decide", wraps=seq.decide) as decide:
            _, result = seq.play(self.world, self.p, "priced_audit")
        self.assertEqual(decide.call_args_list[0].args[0], {"history": True})
        self.assertEqual(decide.call_args_list[1].args[0], {"history": True, "audit_release": True})
        self.assertEqual(result["source"], "fresh")
        self.assertEqual(result["fee"], self.p["audit_price"] + self.p["fresh_price"])
        _, changed = seq.play(self.world | {"overlap": False}, self.p, "priced_audit")
        self.assertEqual(changed["source"], "reuse")
        _, negative = seq.play(self.world | {"fresh": False}, self.p, "priced_audit")
        self.assertEqual(negative["source"], result["source"])
        self.assertTrue(result["deploy"])
        self.assertFalse(negative["deploy"])

    def test_stop_and_expired_audits_need_no_unpurchased_data(self):
        for arm in ("fixed_source", "priced_audit"):
            obs, result = seq.play({"history": False}, self.p, arm)
            self.assertEqual(obs, {"history": False})
            self.assertEqual(
                (result["source"], result["fee"], result["audited"]), ("stop", 0, False)
            )
        stress = self.p | op.SPEC["settings"]["stress"]
        obs, result = seq.play({"history": True, "fresh": False}, stress, "priced_audit")
        self.assertNotIn("audit_release", obs)
        self.assertFalse(result["audited"])
        self.assertEqual(result["fee"], stress["fresh_price"])

    def test_both_arms_can_purchase_the_same_timely_audit(self):
        obs = seq.observe(self.world, self.p)
        self.assertNotEqual(seq.decide(obs, self.p, "fixed_source"), "audit")
        for arm in ("fixed_source", "priced_audit"):
            with self.subTest(arm=arm), patch.object(seq, "decide", side_effect=["audit", "fresh"]):
                received, result = seq.play(self.world, self.p, arm)
                self.assertTrue(result["audited"])
                self.assertEqual(received["audit_release"], self.world["overlap"])
                self.assertEqual(result["fee"], self.p["audit_price"] + self.p["fresh_price"])

    def test_runner_guards_delays_and_purchase_options(self):
        for arm, delay, requests in (
            ("fixed_source", 3, ["audit"]),
            ("priced_audit", 3, ["audit"]),
            ("priced_audit", 2, ["audit", "fresh"]),
            ("priced_audit", 1, ["audit", "audit"]),
            ("priced_audit", 1, ["effect"]),
        ):
            with self.subTest(requests=requests), patch.object(seq, "decide", side_effect=requests):
                with self.assertRaises(ValueError):
                    seq.play(self.world, self.p | {"audit_delay": delay}, arm)

    def test_reference_decisions_and_independent_fees_for_all_binary_reports(self):
        for setting in op.SPEC["settings"].values():
            p = self.p | setting
            for values in product((False, True), repeat=4):
                world = dict(
                    zip(("history", "overlap", "reuse", "fresh"), values, strict=True), effect=1
                )
                for arm in ("fixed_source", "priced_audit"):
                    _, decision = seq.play(world, p, arm)
                    self.assertEqual(decision, op.decide(op.observe(world, p), p, arm))
                    audit = validation.score(world, decision, p)
                    self.assertEqual(decision["fee"], audit["fees"])
