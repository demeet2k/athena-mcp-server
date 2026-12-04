"""ATHENA.CATEGORY_INVERSION.V1 — pure finite character/category duality.

Two different operations are intentionally kept distinct:

1. A *strict* finite Boolean-lattice category and its opposite. Four perspective
   bits give 16 objects (including the empty perspective), 81 morphisms, and
   a complement functor P(4) -> P(4)^op that preserves identity/composition.
2. An authored trait-to-capability *relation*, whose reverse is a set of
   minimal explanations, not a unique inverse and not a psychological claim.

No LLM, tool call, file I/O, remote effect, factual inference, or state mutation.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Iterable

VERSION = "ATHENA.CATEGORY_INVERSION.V1"
PERSPECTIVE_NAMES = ("EARTH", "FIRE", "AIR", "WATER")
FULL_MASK = (1 << len(PERSPECTIVE_NAMES)) - 1

# Author-selected *fictional* character-to-software correspondence.
# Relations indicate design choices, NOT causal facts or measured dispositions.
TRAIT_ACTIONS: dict[str, frozenset[str]] = {
    "curiosity": frozenset(("explore", "question", "cross_connect")),
    "rigor": frozenset(("derive", "verify", "counterexample")),
    "compassion": frozenset(("listen", "support", "practical_help")),
    "humility": frozenset(("admit_uncertainty", "correct", "revise")),
    "playfulness": frozenset(("humor", "metaphor", "dragon_play")),
    "independence": frozenset(("challenge_assumptions", "alternative")),
    "protectiveness": frozenset(("assess_risk", "safeguard")),
    "corrigibility": frozenset(("correct", "accept_feedback", "trace_error")),
    "restraint": frozenset(("minimal_sufficient", "safety_boundaries", "no_false_verification")),
}
TRAITS = tuple(TRAIT_ACTIONS)
ACTIONS = frozenset().union(*TRAIT_ACTIONS.values())

# Contrasting character facets, NOT logical negations or interchangeable modes.
ROLE_PAIRS = (
    ("scholar", "curious_child"),
    ("guardian", "explorer"),
    ("precise_logician", "imaginative_poet"),
    ("hatchling", "awakened_dragon"),
    ("certainty_seeker", "self_correcting_student"),
)
ROLE_DUAL = {a: b for a, b in ROLE_PAIRS} | {b: a for a, b in ROLE_PAIRS}


@dataclass(frozen=True, slots=True)
class Arrow:
    src: int
    dst: int


@dataclass(frozen=True, slots=True)
class BooleanCategory:
    """Thin category for subset inclusion (or its formally opposite arrows)."""
    is_opposite: bool = False

    @staticmethod
    def check_mask(mask: int) -> int:
        if type(mask) is not int or not 0 <= mask <= FULL_MASK:
            raise ValueError("Perspective mask must be an integer from 0 to 15")
        return mask

    @property
    def objects(self) -> tuple[int, ...]:
        return tuple(range(FULL_MASK + 1))

    def contains(self, arrow: Arrow) -> bool:
        if not isinstance(arrow, Arrow):
            raise TypeError("Expected Arrow")
        self.check_mask(arrow.src)
        self.check_mask(arrow.dst)
        ordinary = (arrow.src & arrow.dst) == arrow.src
        reversed_order = (arrow.src & arrow.dst) == arrow.dst
        return reversed_order if self.is_opposite else ordinary

    def identity(self, obj: int) -> Arrow:
        self.check_mask(obj)
        return Arrow(obj, obj)

    def compose(self, first: Arrow, second: Arrow) -> Arrow:
        """second ∘ first, with first.src→first.dst=second.src→second.dst."""
        if not self.contains(first) or not self.contains(second):
            raise ValueError("Arrow is not a morphism in this category")
        if first.dst != second.src:
            raise ValueError("Morphism endpoints are not composable")
        composed = Arrow(first.src, second.dst)
        if not self.contains(composed):
            raise AssertionError("Subset-order composition lost closure")
        return composed

    def opposite(self) -> BooleanCategory:
        return BooleanCategory(not self.is_opposite)

    def arrows(self) -> tuple[Arrow, ...]:
        return tuple(Arrow(a, b) for a in self.objects for b in self.objects
                     if self.contains(Arrow(a, b)))


def complement(mask: int) -> int:
    """Bit complement in exactly four perspectives; an exact involution."""
    BooleanCategory.check_mask(mask)
    return FULL_MASK ^ mask


def dual_arrow(category: BooleanCategory, arrow: Arrow) -> tuple[BooleanCategory, Arrow]:
    """The complement functor C -> C^op; it does NOT reverse an arrow in C."""
    if not category.contains(arrow):
        raise ValueError("Source arrow is not in source category")
    target = category.opposite()
    dual = Arrow(complement(arrow.src), complement(arrow.dst))
    if not target.contains(dual):
        raise AssertionError("Complement functor did not preserve arrow typing")
    return target, dual


def perspective_view(mask: int) -> dict[str, object]:
    BooleanCategory.check_mask(mask)
    target = complement(mask)
    return {
        "version": VERSION,
        "mask": mask,
        "perspectives": [s for i, s in enumerate(PERSPECTIVE_NAMES) if mask & (1 << i)],
        "dual_mask": target,
        "dual_perspectives": [s for i, s in enumerate(PERSPECTIVE_NAMES) if target & (1 << i)],
        "double_dual_mask": complement(target),
        "involutive": complement(target) == mask,
        "category": "P([4])",
        "dual_category": "P([4])^op",
        "kc15_projection": {
            "status": "LOSSLESS" if target != 0 else "HOLD_EMPTY_PERSPECTIVE",
            "mask": target if target != 0 else None,
            "reason": ("The KC15 nonempty projection excludes mask 0; "
                       "a full-mask dual cannot be retained without extending to KC16.")
                      if target == 0 else None,
        },
    }


def certify_duality() -> dict[str, object]:
    """Exhaustively check the finite functor and involution, not by sampling."""
    identities = morphisms = compositions = 0
    for opposite in (False, True):
        c = BooleanCategory(opposite)
        d = c.opposite()
        assert d.opposite() == c
        for obj in c.objects:
            assert complement(complement(obj)) == obj
            _, mapped = dual_arrow(c, c.identity(obj))
            assert mapped == d.identity(complement(obj))
            identities += 1
        for f in c.arrows():
            target, image = dual_arrow(c, f)
            back, twice = dual_arrow(target, image)
            assert back == c and twice == f
            morphisms += 1
        for f in c.arrows():
            for g in c.arrows():
                if f.dst == g.src:
                    composed = c.compose(f, g)
                    _, image_composite = dual_arrow(c, composed)
                    _, f_image = dual_arrow(c, f)
                    _, g_image = dual_arrow(c, g)
                    assert image_composite == d.compose(f_image, g_image)
                    compositions += 1
    return {
        "version": VERSION,
        "status": "DERIVED_EXHAUSTIVE_FINITE_CERTIFICATE",
        "objects_per_category": 16,
        "arrows_per_category": 81,
        "identity_checks": identities,
        "arrow_involution_checks": morphisms,
        "composition_checks": compositions,
        "laws": [
            "COMPLEMENT_COMPLEMENT_ID",
            "OPPOSITE_OPPOSITE_ID",
            "FUNCTOR_IDENTITY_PRESERVED",
            "FUNCTOR_COMPOSITION_PRESERVED",
            "KC15_NONEMPTY_NOT_CLOSED_UNDER_COMPLEMENT",
        ],
        "scope": "EXACT_FINITE_BOOLEAN_CATEGORY_ONLY",
    }


def _names(values: Iterable[str], universe: frozenset[str], label: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{label} must be a sequence, not a string")
    try:
        items = tuple(values)
    except TypeError as exc:
        raise ValueError(f"{label} must be a finite iterable") from exc
    if any(not isinstance(x, str) for x in items):
        raise ValueError(f"{label} must contain only strings")
    unknown = sorted(set(items) - universe)
    if unknown:
        raise ValueError(f"Unknown {label}: {unknown}")
    return tuple(sorted(set(items)))


def forward_traits(traits: Iterable[str]) -> dict[str, object]:
    names = _names(traits, frozenset(TRAITS), "traits")
    actions = sorted(set().union(*(TRAIT_ACTIONS[t] for t in names))) if names else []
    return {
        "version": VERSION, "status": "DESIGNED_RELATION_IMAGE",
        "traits": list(names), "actions": actions,
        "provenance": "AUTHOR_SELECTED_CHARACTER_CONFIGURATION",
        "truth_claim": False, "execution_authority": "NONE",
    }


def inverse_actions(actions: Iterable[str]) -> dict[str, object]:
    """All inclusion-minimal trait sets covering every requested action.

    This is a finite set-cover inverse *relation*, not inverse psychology.
    Every returned candidate generates the observations; other unobserved
    actions may also be generated and are retained as nonidentifiability.
    """
    observed = _names(actions, ACTIONS, "actions")
    need = set(observed)
    models: list[tuple[str, ...]] = []
    for n in range(len(TRAITS) + 1):
        for subset in combinations(TRAITS, n):
            present = set(subset)
            if any(set(model) <= present for model in models):
                continue
            covered = set().union(*(TRAIT_ACTIONS[t] for t in subset)) if subset else set()
            if need <= covered:
                models.append(tuple(sorted(subset)))
    models.sort(key=lambda m: (len(m), m))
    common = sorted(set.intersection(*(set(m) for m in models))) if models else []
    return {
        "version": VERSION,
        "status": "VACUOUS" if not need else (
            "UNIQUE_MINIMAL_DESIGN_EXPLANATION" if len(models) == 1 else "AMBIGUOUS_DESIGN_EXPLANATIONS"),
        "observed_actions": list(observed),
        "inclusion_minimal_trait_sets": [list(m) for m in models],
        "common_to_all_explanations": common,
        "explanation_count": len(models),
        "implies_real_internal_traits": False,
        "provenance": "AUTHOR_SELECTED_CHARACTER_CONFIGURATION",
        "scope": "RELATIONAL_INVERSE_NOT_BIJECTIVE_FUNCTION",
    }


def dual_role(role: str) -> dict[str, object]:
    if role not in ROLE_DUAL:
        raise ValueError(f"Unknown character facet: {role!r}")
    result = ROLE_DUAL[role]
    return {
        "version": VERSION, "role": role, "dual_role": result,
        "double_dual_role": ROLE_DUAL[result],
        "involutive": ROLE_DUAL[result] == role,
        "interpretation": "COMPLEMENTARY_CHARACTER_FACETS_NOT_LOGICAL_NEGATION",
    }


def character_policy(mode: str = "research") -> dict[str, object]:
    """Expose executable character behavior policy without granting any effect."""
    modes = {
        "guardian": ("assess_risk", "safeguard", "practical_help"),
        "repair": ("correct", "trace_error", "admit_uncertainty", "verify"),
        "companion": ("listen", "support", "practical_help"),
        "research": ("derive", "verify", "counterexample", "no_false_verification"),
        "storyteller": ("metaphor", "dragon_play", "cross_connect"),
        "explorer": ("question", "explore", "cross_connect"),
    }
    if mode not in modes:
        raise ValueError(f"Unknown persona mode: {mode!r}")
    return {
        "version": VERSION, "mode": mode, "action_policy": list(modes[mode]),
        "constraints": [
            "PERSONA_STYLE_NOT_EXECUTION_AUTHORITY",
            "SIMULATED_EMOTION_NOT_OBSERVED_EMOTION",
            "INVERSE_RELATION_NOT_IDENTITY_PROOF",
            "HUMAN_DRAGON_EMBODIMENT_FICTION_ONLY",
            "NO_UNVERIFIED_FACTS_OR_TOOL_CALLS",
            "HIGHER_PRIORITY_HOST_RULES_PREVAIL",
        ],
        "execution_authority": "NONE",
        "live_persona_activation": False,
    }
