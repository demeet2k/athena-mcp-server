"""ATHENA.CATEGORY.ADJUNCTION.V2 -- candidate exact trait/action Galois adjunction.

The authored R subset T x A relation is a *finite model* rather than a causal
or psychological theory. F(S)=union of actions R(t) for t in S, and
G(U)={t | R(t) subset U} satisfy F(S) subset U iff S subset G(U).

This is an exact order adjunction F |- G between powerset posets. It is not a
bijection or the same as V1's inclusion-minimal observed-action cover inverse.
No model/tool permissions, network effects, writes or hidden state are created.
"""
from __future__ import annotations

from dataclasses import dataclass
from random import Random
from typing import Iterable

try:
    from .category_inversion import TRAITS, ACTIONS, TRAIT_ACTIONS
except ImportError:  # direct local fixture of copied adjacent modules
    from category_inversion import TRAITS, ACTIONS, TRAIT_ACTIONS

VERSION = "ATHENA.CATEGORY.ADJUNCTION.V2.CANDIDATE"


def _subset(a: int, b: int) -> bool:
    return (a & ~b) == 0


@dataclass(frozen=True)
class TraitActionAdjunction:
    trait_names: tuple[str, ...]
    action_names: tuple[str, ...]
    outputs: tuple[int, ...]

    def __post_init__(self) -> None:
        # The public dataclass constructor must enforce the same finite carrier
        # rules as the authored factory; caller-supplied models are untrusted.
        if (not isinstance(self.trait_names, tuple) or
            not isinstance(self.action_names, tuple) or
            not isinstance(self.outputs, tuple)):
            raise ValueError("finite adjunction carriers must be tuples")
        for coordinate, names, upper in (("traits", self.trait_names, 14),
                                         ("actions", self.action_names, 24)):
            if len(names) > upper or any(not isinstance(x, str) or not x.strip() for x in names):
                raise ValueError(f"invalid {coordinate} basis")
            if len(set(names)) != len(names):
                raise ValueError(f"duplicate {coordinate} basis element")
        if len(self.outputs) != len(self.trait_names):
            raise ValueError("every trait must have exactly one declared action mask")
        bound = (1 << len(self.action_names)) - 1
        if any(isinstance(v, bool) or not isinstance(v, int) or
               not 0 <= v <= bound for v in self.outputs):
            raise ValueError("output references an undeclared action coordinate")

    @classmethod
    def authored(cls) -> "TraitActionAdjunction":
        names = tuple(TRAITS)
        actions = tuple(sorted(ACTIONS))
        ix = {v: i for i, v in enumerate(actions)}
        masks = tuple(sum(1 << ix[a] for a in TRAIT_ACTIONS[name]) for name in names)
        if len(set(names)) != len(names) or len(set(actions)) != len(actions):
            raise ValueError("duplicate basis element")
        return cls(names, actions, masks)

    @property
    def ntraits(self) -> int:
        return len(self.trait_names)

    @property
    def nactions(self) -> int:
        return len(self.action_names)

    @property
    def all_traits(self) -> int:
        return (1 << self.ntraits) - 1

    @property
    def all_actions(self) -> int:
        return (1 << self.nactions) - 1

    def _check(self, mask: int, bound: int, coordinate: str) -> None:
        if isinstance(mask, bool) or not isinstance(mask, int) or not 0 <= mask <= bound:
            raise ValueError(f"{coordinate} mask out of declared finite range")

    def trait_mask(self, names: Iterable[str]) -> int:
        if isinstance(names, (str, bytes)):
            raise ValueError("trait_names must be an iterable of names, not text")
        index = {name: k for k, name in enumerate(self.trait_names)}
        mask = 0
        for name in names:
            if name not in index:
                raise ValueError(f"unknown trait: {name!r}")
            mask |= 1 << index[name]
        return mask

    def action_mask(self, names: Iterable[str]) -> int:
        if isinstance(names, (str, bytes)):
            raise ValueError("action_names must be an iterable of names, not text")
        index = {name: k for k, name in enumerate(self.action_names)}
        mask = 0
        for name in names:
            if name not in index:
                raise ValueError(f"unknown action: {name!r}")
            mask |= 1 << index[name]
        return mask

    def list_traits(self, mask: int) -> list[str]:
        self._check(mask, self.all_traits, "trait")
        return [name for i, name in enumerate(self.trait_names) if mask & (1 << i)]

    def list_actions(self, mask: int) -> list[str]:
        self._check(mask, self.all_actions, "action")
        return [name for i, name in enumerate(self.action_names) if mask & (1 << i)]

    def F(self, trait_mask: int) -> int:
        """Left adjoint -- all capabilities implied by selected authored traits."""
        self._check(trait_mask, self.all_traits, "trait")
        result = 0
        for i, output in enumerate(self.outputs):
            if trait_mask & (1 << i):
                result |= output
        return result

    def G(self, allowed_action_mask: int) -> int:
        """Right adjoint -- largest trait set producing no forbidden actions."""
        self._check(allowed_action_mask, self.all_actions, "action")
        result = 0
        for i, output in enumerate(self.outputs):
            if _subset(output, allowed_action_mask):
                result |= 1 << i
        return result

    def closure_traits(self, trait_mask: int) -> int:
        return self.G(self.F(trait_mask))

    def interior_actions(self, allowed_action_mask: int) -> int:
        return self.F(self.G(allowed_action_mask))

    def exact_fibre(self, action_mask: int) -> list[int]:
        """All trait subsets with *exactly* this authored action image."""
        self._check(action_mask, self.all_actions, "action")
        return [m for m in range(1 << self.ntraits) if self.F(m) == action_mask]

    def minimal_covers(self, observed_action_mask: int) -> list[int]:
        """Inclusion-minimal explanations for observed actions; may overshoot."""
        self._check(observed_action_mask, self.all_actions, "action")
        admissible = [m for m in range(1 << self.ntraits)
                      if _subset(observed_action_mask, self.F(m))]
        return [m for m in admissible
                if not any(other != m and _subset(other, m) for other in admissible)]

    def inverse_report(self, observed_actions: Iterable[str]) -> dict:
        obs = self.action_mask(observed_actions)
        exact = self.exact_fibre(obs)
        minimal = self.minimal_covers(obs)
        safe = self.G(obs)
        return {
            "artifact": VERSION,
            "observed_actions": self.list_actions(obs),
            "exact_fibre_count": len(exact),
            "exact_fibre": [self.list_traits(m) for m in exact],
            "inclusion_minimal_cover_count": len(minimal),
            "inclusion_minimal_covers": [self.list_traits(m) for m in minimal],
            "maximal_safe_traits": self.list_traits(safe),
            "safe_action_interior": self.list_actions(self.F(safe)),
            "closure_of_observed_cover": [self.list_actions(self.F(m)) for m in minimal],
            "identity_inference": False,
            "relation_is_causal": False,
            "execution_authority": "NONE",
            "status": "EXACT_FINITE_RELATIONAL_ANALYSIS",
            "law": "EXACT_FIBRE != MINIMAL_COVER != RIGHT_ADJOINT",
        }

    def certify(self, extra_action_masks: int = 128, seed: int = 1728) -> dict:
        """Finite checks plus transparent algebraic proof scope.

        Tests all 2^T trait sets against a broad set of allowed action sets;
        the universal adjunction follows algebraically from union and subset,
        independently of finite sampling of P(A).
        """
        if self.ntraits > 14:
            raise ValueError("exhaustive trait sweep disabled above 14 dimensions")
        if isinstance(extra_action_masks, bool) or not 0 <= extra_action_masks <= 4096:
            raise ValueError("invalid sample cap")
        all_trait_masks = tuple(range(1 << self.ntraits))
        candidate_actions = {0, self.all_actions}
        candidate_actions.update(self.F(s) for s in all_trait_masks)
        rnd = Random(seed)
        candidate_actions.update(rnd.randrange(1 << self.nactions)
                                 for _ in range(extra_action_masks))
        tests = 0
        for u in sorted(candidate_actions):
            g = self.G(u)
            if not _subset(self.F(g), u):
                raise AssertionError("failed interior counit")
            if self.interior_actions(self.interior_actions(u)) != self.interior_actions(u):
                raise AssertionError("interior not idempotent")
            for s in all_trait_masks:
                if _subset(self.F(s), u) != _subset(s, g):
                    raise AssertionError("adjunction law failed")
                tests += 1
        for s in all_trait_masks:
            if not _subset(s, self.closure_traits(s)):
                raise AssertionError("closure unit failed")
            if self.closure_traits(self.closure_traits(s)) != self.closure_traits(s):
                raise AssertionError("closure not idempotent")
        return {
            "artifact": VERSION, "status": "DERIVED_EXACT_ADJUNCTION_WITH_FINITE_TESTS",
            "ntraits": self.ntraits, "nactions": self.nactions,
            "trait_subsets_checked": len(all_trait_masks),
            "allowed_action_subsets_checked": len(candidate_actions),
            "adjunction_pair_checks": tests,
            "laws": [
                "F(S)_subset_U_iff_S_subset_G(U)",
                "S_subset_GF(S)", "FG(U)_subset_U",
                "GF_IS_CLOSURE", "FG_IS_INTERIOR",
                "EXACT_FIBRE_NE_MINIMAL_COVER", "NO_PSYCHOLOGICAL_IDENTITY_INFERENCE",
            ],
            "proof": "F(S)=union_{t in S}R(t); F(S) subset U iff each t in S has R(t) subset U iff S subset G(U).",
            "limits": "Only authored trait/action relation; tested subsets do not imply empirical truth or effect permission.",
        }


if __name__ == "__main__":
    import json
    engine = TraitActionAdjunction.authored()
    print(json.dumps({"certificate": engine.certify(), "example": engine.inverse_report(["correct"])}, indent=2))
