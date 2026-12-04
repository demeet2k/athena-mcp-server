"""Structural preservation / counterexample tests for finite F |- G.

Proves that F preserves joins and G preserves meets, and explicitly constructs
counterexamples to the tempting but false stronger claims about meets/joins.
"""
import itertools
import random
import unittest

from athena_mcp.category_adjunction_v2 import TraitActionAdjunction


class AdjunctionPreservationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = TraitActionAdjunction.authored()

    def test_left_adjoint_preserves_all_binary_joins(self):
        a = self.a
        images = [a.F(s) for s in range(1 << a.ntraits)]
        self.assertEqual(images[0], 0)
        for s, t in itertools.product(range(len(images)), repeat=2):
            self.assertEqual(images[s | t], images[s] | images[t])

    def test_right_adjoint_preserves_sampled_binary_meets(self):
        a = self.a
        rng = random.Random(312)
        samples = [0, a.all_actions, a.action_mask(["correct"])]
        samples += [rng.randrange(1 << a.nactions) for _ in range(256)]
        self.assertEqual(a.G(a.all_actions), a.all_traits)
        values = {u: a.G(u) for u in samples}
        for u, v in itertools.product(samples, repeat=2):
            self.assertEqual(a.G(u & v), values[u] & values[v])

    def test_F_not_meet_preserving_concrete_fictional_relation_rival(self):
        a = self.a
        first = a.trait_mask(["humility"])
        second = a.trait_mask(["corrigibility"])
        intersection = a.F(first) & a.F(second)
        self.assertEqual(a.F(first & second), 0)
        self.assertNotEqual(intersection, 0)
        self.assertIn("correct", a.list_actions(intersection))

    def test_G_not_join_preserving_concrete_fictional_relation_rival(self):
        a = self.a
        # Select an authored multi-output trait and split its actions in two.
        for i, output in enumerate(a.outputs):
            actions = a.list_actions(output)
            if len(actions) < 2:
                continue
            u = a.action_mask(actions[:1])
            v = a.action_mask(actions[1:])
            full = a.G(u | v)
            parts = a.G(u) | a.G(v)
            self.assertTrue(full & (1 << i))
            self.assertFalse(parts & (1 << i))
            self.assertNotEqual(full, parts)
            break
        else:
            self.fail("Authored relation has no multi-action trait; no rival witness available")


if __name__ == "__main__":
    unittest.main()
