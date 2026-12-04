"""Independent exact brute-force oracle for the V2 trait/action right adjoint.

The exhaustive subset oracle has different structure from G(U)'s direct per-trait
calculation. This is a finite fixture, not a general empirical authorization.
"""
from __future__ import annotations

import random
import unittest

from athena_mcp.category_adjunction_v2 import TraitActionAdjunction


class V2IndependentOracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = TraitActionAdjunction.authored()
        cls.all_trait_masks = tuple(range(1 << cls.a.ntraits))
        cls.images = tuple(cls.a.F(s) for s in cls.all_trait_masks)

    def exhaustive_brute_maximum(self, allowed_actions: int) -> int:
        """Union of every admissible trait subset; does not use G anywhere."""
        result = 0
        for s, image in zip(self.all_trait_masks, self.images):
            if (image & ~allowed_actions) == 0:
                result |= s
        return result

    def test_different_constructive_routes_agree_on_observed_and_random_inputs(self):
        rng = random.Random(1728)
        choices = {0, self.a.all_actions, self.a.action_mask(["correct"])}
        choices.update(self.images)
        choices.update(rng.randrange(1 << self.a.nactions) for _ in range(2048))
        for u in choices:
            self.assertEqual(self.a.G(u), self.exhaustive_brute_maximum(u))

    def test_counit_and_unit_reconstruct_from_distinct_oracle(self):
        rng = random.Random(144)
        for _ in range(1024):
            s = rng.randrange(1 << self.a.ntraits)
            u = rng.randrange(1 << self.a.nactions)
            all_reachable = self.exhaustive_brute_maximum(u)
            self.assertEqual((self.a.F(s) & ~u) == 0, (s & ~all_reachable) == 0)
            self.assertEqual(self.a.F(all_reachable) & ~u, 0)
            self.assertEqual(s & ~self.a.closure_traits(s), 0)

    def test_invalid_observation_not_false_exact_inverse(self):
        u = self.a.action_mask(["correct"])
        self.assertEqual([s for s, image in zip(self.all_trait_masks, self.images) if image == u], [])
        self.assertEqual(self.exhaustive_brute_maximum(u), 0)
        self.assertNotEqual(self.a.minimal_covers(u), [])


if __name__ == "__main__":
    unittest.main()
