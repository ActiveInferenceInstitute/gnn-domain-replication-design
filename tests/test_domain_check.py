from fractions import Fraction
from unittest import TestCase

from scripts.domain_check import ROOT, build, exact_variance, recompute


class CohortFloorTest(TestCase):
    def test_hand_computed_control(self):
        self.assertEqual(exact_variance(1, 1, 1, reused=True), Fraction(2, 3))
        self.assertEqual(exact_variance(1, 1, 1, reused=False), Fraction(2, 3))
        self.assertEqual(exact_variance(16, 1, 1, reused=True), Fraction(17, 33))
        self.assertEqual(exact_variance(16, 1, 1, reused=False), Fraction(1, 9))

    def test_floor_and_independent_ordering(self):
        for row in build()["measures"]["rows"]:
            reused = Fraction(row["same_cohort"])
            fresh = Fraction(row["distinct_cohorts"])
            self.assertGreater(reused, Fraction(row["shared_cohort_floor"]))
            if row["reports"] > 1:
                self.assertGreater(reused, fresh)
            else:
                self.assertEqual(reused, fresh)

    def test_record_reproduces(self):
        self.assertEqual(recompute(), (ROOT / "evidence/domain-check.json").read_bytes())
