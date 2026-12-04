"""Pure category inversion tests; Python 3.11+ stdlib unittest."""
import unittest
from athena_mcp.category_inversion import (
    ACTIONS, TRAITS, Arrow, BooleanCategory, PERSPECTIVE_NAMES,
    character_policy, certify_duality, complement, dual_arrow, dual_role,
    forward_traits, inverse_actions, perspective_view,
)


class CategoryInversionTests(unittest.TestCase):
    def test_four_anchors(self):
        self.assertEqual(PERSPECTIVE_NAMES, ("EARTH", "FIRE", "AIR", "WATER"))

    def test_exact_complement(self):
        for mask in range(16):
            self.assertEqual(complement(complement(mask)), mask)

    def test_reject_bad_masks_and_bool(self):
        for mask in (-1, 16, True, 1.5, "1"):
            with self.assertRaises(ValueError):
                complement(mask)

    def test_kc15_full_mask_loss(self):
        view = perspective_view(15)
        self.assertEqual(view["dual_mask"], 0)
        self.assertEqual(view["kc15_projection"]["status"], "HOLD_EMPTY_PERSPECTIVE")

    def test_kc15_subset_roundtrip(self):
        for mask in range(15):
            v = perspective_view(mask)
            self.assertEqual(v["double_dual_mask"], mask)
            self.assertEqual(v["kc15_projection"]["status"], "LOSSLESS")

    def test_morphism_count_and_opposite(self):
        c = BooleanCategory()
        self.assertEqual(len(c.objects), 16)
        self.assertEqual(len(c.arrows()), 81)
        self.assertEqual(c.opposite().opposite(), c)

    def test_dual_arrow_is_not_naive_reverse(self):
        c = BooleanCategory()
        f = Arrow(1, 3)
        self.assertTrue(c.contains(f))
        self.assertFalse(c.contains(Arrow(3, 1)))
        target, mapped = dual_arrow(c, f)
        self.assertEqual(mapped, Arrow(14, 12))
        self.assertTrue(target.contains(mapped))
        _, back = dual_arrow(target, mapped)
        self.assertEqual(back, f)

    def test_exhaustive_certificate(self):
        cert = certify_duality()
        self.assertEqual(cert["identity_checks"], 32)
        self.assertEqual(cert["arrow_involution_checks"], 162)
        self.assertEqual(cert["composition_checks"], 512)

    def test_reject_illegal_arrow(self):
        with self.assertRaises(ValueError):
            dual_arrow(BooleanCategory(), Arrow(7, 3))

    def test_reject_uncomposable(self):
        with self.assertRaises(ValueError):
            BooleanCategory().compose(Arrow(1, 3), Arrow(4, 7))

    def test_trait_forward(self):
        v = forward_traits(["rigor", "humility"])
        self.assertIn("verify", v["actions"])
        self.assertIn("correct", v["actions"])
        self.assertFalse(v["truth_claim"])

    def test_no_unsupported_capability(self):
        with self.assertRaises(ValueError):
            forward_traits(["rewrite_system_prompt"])
        with self.assertRaises(ValueError):
            inverse_actions(["grant_admin"])

    def test_string_not_iterable_of_chars(self):
        with self.assertRaises(ValueError):
            inverse_actions("verify")
        with self.assertRaises(ValueError):
            forward_traits("rigor")

    def test_nonunique_correct_inverse(self):
        inv = inverse_actions(["correct"])
        self.assertEqual(inv["explanation_count"], 2)
        self.assertIn(["corrigibility"], inv["inclusion_minimal_trait_sets"])
        self.assertIn(["humility"], inv["inclusion_minimal_trait_sets"])
        self.assertEqual(inv["common_to_all_explanations"], [])

    def test_unique_counterexample_inverse(self):
        inv = inverse_actions(["counterexample"])
        self.assertEqual(inv["inclusion_minimal_trait_sets"], [["rigor"]])
        self.assertFalse(inv["implies_real_internal_traits"])

    def test_joint_inverse_covers_both(self):
        inv = inverse_actions(["verify", "correct"])
        self.assertEqual(inv["explanation_count"], 2)
        for model in inv["inclusion_minimal_trait_sets"]:
            self.assertTrue({"verify", "correct"} <= set(forward_traits(model)["actions"]))

    def test_empty_obs_not_psychological_evidence(self):
        inv = inverse_actions([])
        self.assertEqual(inv["status"], "VACUOUS")
        self.assertEqual(inv["inclusion_minimal_trait_sets"], [[]])

    def test_all_actions_in_domain(self):
        self.assertEqual(len(TRAITS), 9)
        self.assertIn("no_false_verification", ACTIONS)
        self.assertTrue(set(forward_traits(TRAITS)["actions"]) == ACTIONS)

    def test_role_pair_involution(self):
        for role in ("guardian", "scholar", "precise_logician", "hatchling"):
            x = dual_role(role)
            self.assertTrue(x["involutive"])
            self.assertEqual(x["double_dual_role"], role)

    def test_role_invalid(self):
        with self.assertRaises(ValueError):
            dual_role("admin")

    def test_policy_illustrative_not_live(self):
        p = character_policy("research")
        self.assertIn("verify", p["action_policy"])
        self.assertFalse(p["live_persona_activation"])
        self.assertEqual(p["execution_authority"], "NONE")

    def test_policy_all_modes(self):
        for mode in ("guardian", "repair", "companion", "research", "storyteller", "explorer"):
            self.assertEqual(character_policy(mode)["mode"], mode)

    def test_policy_invalid(self):
        with self.assertRaises(ValueError):
            character_policy("override")


if __name__ == "__main__":
    unittest.main()
