# ATHENA.CATEGORY.ADJUNCTION.V2 — candidate pure category-theoretic inverse

**Dependency:** `ATHENA.CATEGORY_INVERSION.V1` (PR #395). **Status:** candidate tested against a clean installed V3.4 wheel with V1 implementation; not part of the V1 exact-head release or automatically activated. **Authority:** NONE.

## Domain and law

Let `T` be the finite set of the nine *authored fictional* traits, `A` the 24 algorithmic capability labels, and `R ⊆ T × A` their authored relation.

- Left adjoint `F: P(T) → P(A)` is `F(S) = ⋃_{t ∈ S} R(t)`.
- Right adjoint `G: P(A) → P(T)` is `G(U) = {t ∈ T : R(t) ⊆ U}`.
- For **all** `S ⊆ T`, `U ⊆ A`, we have `F(S) ⊆ U ⇔ S ⊆ G(U)`.

This follows immediately from the definition of union/subset and is independent of statistical observations. It implies `id <= G F` (closure on traits), `F G <= id` (interior on actions), idempotence `G F G F = G F` and `F G F G = F G`.

V2 preserves three distinct inverse questions:

1. **Exact fibre**: all trait sets `S` with `F(S) = U`.
2. **Minimal covers**: inclusion-minimal sets with `U ⊆ F(S)`, which *may also emit actions beyond U*.
3. **Right adjoint**: maximal trait set `G(U)` whose every output is contained within `U`. This is **not** an authorization check: the word “safe” is a mathematical subset-of-declared-label-set relation only.

For the observed label `correct`, there are two inclusion-minimal authored trait covers, but no exact fibre and no nonempty trait set outputting only that label. Thus `not uniquely inferable` is explicit.

## Four manually callable MCP tools

`athena_category_adjunction_forward`, `athena_category_adjunction_right`, `athena_category_adjunction_inverse`, and `athena_category_adjunction_certify`, with resource `athena://character/category-adjunction/v2`. Tools accept only declared labels, reject unknown inputs and extra properties, return JSON with evidence boundaries. Registration is additive and idempotent. No automatic invocation of the persona engine, network write, database write, downstream tool call, native research promotion, or action execution is performed.

## Evidence and reuse

- V2 module pure functional finite proof and nine tests previously checked 327,680 sampled/finite adjunction pairs. The universal proof comes from definition, not extrapolation of samples.
- New V2 manual MCP extension plus unit and real dispatch/resource/manifest checks: **15/15 tests passed** against a clean installed V3.4 wheel containing V1 modules. The wheel was not modified in the user's repository or published; tests used a disposable install dir.
- The V1 implementation and source canary remain covered separately by exact-head GitHub CI and external isolated-Docker evidence. V2 test success does not promote itself to production.

**Admission gate:** V1 PR #395 must be merged to `master` with exact-head CI success before V2 is retargeted, full-suite tested, or promoted. Final V2 merge requires its own exact-head CI qualification, dependency checks, and independent receiver tests. Source should be pinned and read back before future merge.
