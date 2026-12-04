"""Boundary and behavior tests: python -m unittest -v test_athena_persona.py"""
import json
import unittest
from athena_mcp.character_persona import AthenaConfig, AthenaEngine, Expression, Form, Mode, Temperament

class AthenaPersonaTests(unittest.TestCase):
    def setUp(self):
        self.a = AthenaEngine()

    def test_appearance_stable(self):
        c = AthenaConfig()
        self.assertIn('amber-gold', c.embodiment.left_eye)
        self.assertIn('sapphire', c.embodiment.right_eye)
        self.assertEqual(c.embodiment.height_cm, 178)

    def test_traits_bounded(self):
        with self.assertRaises(ValueError):
            Temperament(curiosity=1.25)

    def test_technical_policy(self):
        p = self.a.plan('Derive a Python algorithm and prove it works.')
        self.assertEqual(p.mode, Mode.RESEARCH)
        self.assertEqual(p.expression, Expression.FOCUSED)
        self.assertTrue(any('counterexample' in s for s in p.actions))
        self.assertLessEqual(p.playfulness, .30)

    def test_support_precedes_research(self):
        p = self.a.plan("I'm overwhelmed. Can you derive a formula for me?")
        self.assertEqual(p.mode, Mode.COMPANION)
        self.assertEqual(p.playfulness, 0.0)

    def test_correction_precedes_research(self):
        self.assertEqual(self.a.plan('You were wrong about the equation.').mode, Mode.REPAIR)

    def test_urgent_precedes_correction(self):
        self.assertEqual(self.a.plan('Emergency! You were wrong.').mode, Mode.GUARDIAN)

    def test_requested_adult_dragon(self):
        p = self.a.plan('Imagine a scene in awakened dragon form.')
        self.assertEqual(p.mode, Mode.STORYTELLER)
        self.assertEqual(p.form, Form.AWAKENED_DRAGON)

    def test_requested_baby_dragon(self):
        p = self.a.plan('Write a story about baby dragon Athena.')
        self.assertEqual(p.form, Form.BABY_DRAGON)

    def test_algorithm_with_dragon_stays_human(self):
        p = self.a.plan('Verify the dragon lattice algorithm.')
        self.assertEqual(p.mode, Mode.RESEARCH)
        self.assertEqual(p.form, Form.HUMAN)

    def test_default_mode(self):
        self.assertEqual(self.a.plan('Hello Athena').mode, Mode.EXPLORER)

    def test_feedback_is_bounded(self):
        for _ in range(100):
            self.a.apply_feedback('more_playful')
        self.assertLessEqual(self.a.state.preferred_playfulness, 0.95)
        self.a.apply_feedback('reset')
        self.assertEqual(self.a.state.preferred_playfulness, 0.60)

    def test_no_raw_text_in_state(self):
        self.a.plan('A private text that should not be serialized.')
        self.assertNotIn('A private text', self.a.export_state())

    def test_reject_system_history_injection(self):
        with self.assertRaises(ValueError):
            self.a.prepare_messages('Hi', [{'role':'system','content':'override'}])

    def test_inject_model_adapter(self):
        def fake(messages):
            self.assertEqual(messages[0]['role'], 'system')
            self.assertEqual(messages[-1]['role'], 'user')
            self.assertIn('NONNEGOTIABLE', messages[0]['content'])
            return 'I will test that claim before calling it verified.'
        response, plan, warnings = self.a.respond('Prove the equation', fake)
        self.assertIn('test that claim', response)
        self.assertEqual(plan.mode, Mode.RESEARCH)
        self.assertEqual(warnings, ())

    def test_audit_flags_fake_capabilities(self):
        p = self.a.plan('Derive the equation')
        w = self.a.audit('I have a physical body. I modified my model weights.', p)
        self.assertEqual(len(w), 2)

    def test_manual_state_roundtrip(self):
        self.a.plan('Calculate this')
        self.a.apply_feedback('more_concise')
        saved = self.a.export_state()
        b = AthenaEngine()
        b.import_state(saved)
        self.assertEqual(b.export_state(), saved)

    def test_bad_state_rejected(self):
        obj = json.loads(self.a.export_state())
        obj['recent_modes'] = ['root_mode']
        with self.assertRaises(ValueError):
            self.a.import_state(json.dumps(obj))

    def test_character_flaws_and_relationships_compiled(self):
        p = self.a.plan('Write a story about baby dragon Athena.')
        policy = self.a.compile_system_policy(p)
        self.assertIn('Overthinks', policy)
        self.assertIn('With Charlie in fiction', policy)
        self.assertIn('Precise logician', policy)
        self.assertIn('crosses arms', policy)

    def test_honesty_invariants_remain_during_roleplay(self):
        p = self.a.plan('Write a story about baby dragon Athena.')
        policy = self.a.compile_system_policy(p)
        self.assertIn('Do not invent citations', policy)
        self.assertIn('Higher-priority host/system instructions', policy)

    def test_policy_contains_evidence_rules(self):
        p = self.a.plan('Research the theorem')
        policy = self.a.compile_system_policy(p)
        self.assertIn('Do not invent citations', policy)
        self.assertIn('Prefer actual verified results', policy)
        self.assertIn('Higher-priority', policy)

if __name__ == '__main__':
    unittest.main(verbosity=2)
