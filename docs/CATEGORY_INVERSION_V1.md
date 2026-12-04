# ATHENA.CATEGORY_INVERSION.V1 — executable persona/category duality

**Status:** candidate read-only extension for `demeet2k/athena-mcp-server`.
**Language:** Python 3.11+ standard library; no remote calls, database writes or model changes.
**Scope:** finite category + authored character-to-capability inversion + persona turn planning.

## Mathematics

Let `P4=P({EARTH,FIRE,AIR,WATER})`. The category `C` has objects the 16 subsets, and one arrow `A→B` exactly when `A ⊆ B`. Its opposite `C^op` reverses the *order of arrows*. The bitwise-complement functor `D:C→C^op` is defined by `D(A)=U\A` and `D(A→B)=(U\A)→(U\B)` in `C^op`. As a functor, it preserves identity and composition, and its double dual returns the starting arrow. It must **not** be confused with reversing an arrow inside `C`.

Exact exhaustive certificate (both orientations): 16 identities per orientation, 81 morphisms per orientation, 256 composable pairs per orientation; 32 + 162 + 512 checks overall.

`KC15` is the 15 nonempty-subset projection; since `D(U)=∅`, it is **not closed** under complement. Report `HOLD_EMPTY_PERSPECTIVE` rather than pretending an exact dual within 15 addresses.

For fictional traits `T`, authored capabilities `A`, and relation `R⊆T×A`, the forward map is `F(S)=⋃_{t∈S}R(t)`. The inverse for observations `O` returns all inclusion-minimal sets `S⊆T` for which `O⊆F(S)`. These sets are explanations **within the authored map** only; no observed actions establish literal real mental traits, causal attribution, model identity, or consciousness. Inverse outputs must retain rivals and unobserved actions.

## Python API

```python
from athena_mcp.category_inversion import (
    complement, perspective_view, certify_duality, inverse_actions,
    forward_traits, dual_role, character_policy, Arrow, BooleanCategory,
)

assert complement(1) == 14
assert complement(complement(1)) == 1
assert certify_duality()["composition_checks"] == 512
assert inverse_actions(["correct"])["explanation_count"] == 2
assert forward_traits(["rigor"])["actions"] == ["counterexample", "derive", "verify"]

category = BooleanCategory()
opposite, image = category.opposite(), Arrow(14, 12)
assert opposite.contains(image)

from athena_mcp.character_persona import AthenaEngine
assert AthenaEngine().plan("Prove the theorem").mode.value == "research"
```

## MCP integration

`athena_mcp.category_inversion_extension.install_category_inversion()` is called **once** from the package `__init__.py`, after the current extension chain. Adds these read-only tools:

- `athena_category_dual` — four-perspective complement with KC15 loss
- `athena_category_arrow_dual` — typed functor arrow and exact double dual
- `athena_category_certify` — finite exhaustive identity/composition checks
- `athena_character_forward` — traits to capabilities
- `athena_character_inverse` — minimal rival trait-set covers
- `athena_character_dual_role` — named fictional contrasting facets
- `athena_character_policy` — mode-specific policy text as structured data
- `athena_persona_plan` — original v1 engine's deterministic, nonpersistent turn plan

Resource URI: `athena://character/category-inversion/v1`. Manifest organ: `category_inversion`. The extension delegates pre-existing tool calls to the previous handler and never activates a live persona, writes a prompt, creates memory, changes authority, or runs a model.

## Tests

`python -m unittest discover -s tests -p 'test_category_inversion*.py'`

The originally developed persona is copied to `athena_mcp/character_persona.py` and its tests to `tests/test_character_persona.py`. On the isolated local candidate, `python -m unittest discover -s tests -p 'test_*.py'` runs 45 tests (original persona + pure duality + mock integration). Full-repository CI and deployment remain separate acceptance gates.

## Source provenance and limitations

- Input: existing `athena_persona.py` supplied by the preceding user-authorized development, imported as an application-level fictional persona; no hidden-model modifications.
- Proof: exhaustive finite enumeration over a 4-bit Boolean lattice; valid **only** for that finite category.
- Interpretation: software associations are deliberately authored; do not translate them into actual internal states or real-world psychology.
- Persistence: Git commit/PR is code availability, not deployment, runtime availability, or native mathematical promotion.
