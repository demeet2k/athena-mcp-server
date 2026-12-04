"""Independent candidate adjunction checks; no Athena server mutation."""
import unittest
from athena_mcp.category_adjunction_v2 import TraitActionAdjunction
from athena_mcp.category_inversion import inverse_actions

class AdjunctionV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=TraitActionAdjunction.authored()
    def test_declared_domain(self):
        self.assertEqual((self.a.ntraits,self.a.nactions),(9,24))
    def test_adjunction_finite_certificate(self):
        c=self.a.certify(extra_action_masks=128)
        self.assertGreater(c['adjunction_pair_checks'],50000)
        self.assertEqual(c['status'],'DERIVED_EXACT_ADJUNCTION_WITH_FINITE_TESTS')
    def test_inverse_correct_ambiguity_matches_v1(self):
        inv=self.a.inverse_report(['correct'])
        minimal={tuple(x) for x in inv['inclusion_minimal_covers']}
        expected={tuple(x) for x in inverse_actions(['correct'])['inclusion_minimal_trait_sets']}
        self.assertEqual(minimal,expected)
        self.assertEqual(len(minimal),2)
        self.assertEqual(inv['maximal_safe_traits'],[])
    def test_full_image_has_exact_fibre_and_full_safe_traits(self):
        u=self.a.F(self.a.all_traits)
        inv=self.a.inverse_report(self.a.list_actions(u))
        self.assertGreater(inv['exact_fibre_count'],0)
        self.assertEqual(set(inv['maximal_safe_traits']),set(self.a.trait_names))
    def test_unreachable_action_set_vs_cover(self):
        result=self.a.inverse_report(['correct'])
        self.assertEqual(result['exact_fibre_count'],0)
        self.assertTrue(result['inclusion_minimal_covers'])
    def test_empty_observation(self):
        r=self.a.inverse_report([])
        self.assertEqual(r['exact_fibre_count'],1)
        self.assertEqual(r['inclusion_minimal_covers'],[[]])
    def test_bad_masks_rejected(self):
        for val in (-1,self.a.all_traits+1,True,1.0):
            with self.assertRaises(ValueError):self.a.F(val)
        with self.assertRaises(ValueError):self.a.G(-1)
        with self.assertRaises(ValueError):self.a.G(self.a.all_actions+1)
    def test_unknown_names_rejected(self):
        with self.assertRaises(ValueError): self.a.trait_mask(['teleport'])
        with self.assertRaises(ValueError): self.a.action_mask(['is_omniscient'])
    def test_constructor_rejects_invalid_relation_carriers(self):
        cls = TraitActionAdjunction
        bad = [
            (("x", "x"), ("a",), (1, 1)),
            (("x",), ("a", "a"), (1,)),
            (("x",), ("a",), (2,)),
            (("x",), ("a",), (True,)),
            (("x",), ("a",), ()),
            (("",), ("a",), (0,)),
            (["x"], ("a",), (1,)),
        ]
        for traits, actions, outputs in bad:
            with self.subTest(traits=traits, actions=actions, outputs=outputs):
                with self.assertRaises(ValueError): cls(traits, actions, outputs)
    def test_empty_carrier_has_total_adjunction(self):
        trivial = TraitActionAdjunction((), (), ())
        self.assertEqual(trivial.F(0), 0)
        self.assertEqual(trivial.G(0), 0)
        self.assertEqual(trivial.certify(extra_action_masks=0)['adjunction_pair_checks'], 1)
    def test_generated_powerset_scope(self):
        for mask in range(1 << self.a.ntraits):
            traits=self.a.list_traits(mask)
            self.assertEqual(self.a.trait_mask(traits),mask)
            self.assertEqual(self.a.action_mask(self.a.list_actions(self.a.F(mask))),self.a.F(mask))

if __name__ == '__main__': unittest.main()
