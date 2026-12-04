"""ATHENA.CATEGORY.ADJUNCTION.V2 candidate, additive read-only MCP surface.

All outputs are pure mathematical artifacts of an authored trait/action relation.
They do not infer mental states, grant permissions, persist records, or activate
an LLM persona. The active V1 runtime is not modified by importing this file.
"""
from __future__ import annotations

import json
from copy import deepcopy
from functools import lru_cache

from .category_adjunction_v2 import TraitActionAdjunction, VERSION
from .category_inversion import TRAITS, ACTIONS

RESOURCE = {
    "uri": "athena://character/category-adjunction/v2",
    "name": "Athena category adjunction V2 (candidate)",
    "mimeType": "application/json",
    "description": "Pure exact finite F left-adjoint G; separately typed ambiguous inverse and equality fibre.",
}


def _tool(name: str, description: str, field: str | None = None):
    properties = {}
    if field:
        properties[field] = {
            "type": "array", "maxItems": 24, "uniqueItems": True,
            "items": {"type": "string", "minLength": 1, "maxLength": 80},
        }
    return {
        "name": name, "description": description,
        "inputSchema": {"type": "object", "properties": properties,
                        "required": [field] if field else [], "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "openWorldHint": False},
    }


TOOLS = [
    _tool("athena_category_adjunction_forward",
          "Compute exact left-adjoint F for authored fictional trait subset and return GF closure; no action is executed.", "traits"),
    _tool("athena_category_adjunction_right",
          "Compute exact right-adjoint G for declared allowed actions and return FG interior; effect permissions are not granted.", "allowed_actions"),
    _tool("athena_category_adjunction_inverse",
          "Return exact fibre, inclusion-minimal authored covers and maximal safe traits separately; no psychological identity inference.", "observed_actions"),
    _tool("athena_category_adjunction_certify",
          "Verify adjunction identities with finite subset sweeps and show proof scope; no model-reality claim."),
]
NAMES = frozenset(t["name"] for t in TOOLS)
SCHEMAS = {t["name"]: t["inputSchema"] for t in TOOLS}


@lru_cache(maxsize=1)
def _certified_finite_basis() -> dict:
    """Pay the exact finite sweep once; consumers receive defensive copies."""
    return TraitActionAdjunction.authored().certify(extra_action_masks=128, seed=1728)


def invoke(name: str, args: dict) -> dict:
    engine = TraitActionAdjunction.authored()
    if name == "athena_category_adjunction_forward":
        original = engine.trait_mask(args["traits"])
        action_mask = engine.F(original)
        return {
            "artifact": VERSION, "status": "EXACT_FINITE_MODEL",
            "selected_traits": engine.list_traits(original),
            "action_image": engine.list_actions(action_mask),
            "trait_closure": engine.list_traits(engine.closure_traits(original)),
            "closure_unit_preserved": (original & ~engine.closure_traits(original)) == 0,
            "execution_authority": "NONE", "observed_outcome": False,
        }
    if name == "athena_category_adjunction_right":
        allowed = engine.action_mask(args["allowed_actions"])
        traits = engine.G(allowed)
        actions = engine.F(traits)
        return {
            "artifact": VERSION, "status": "EXACT_FINITE_MODEL",
            "declared_allowed_actions": engine.list_actions(allowed),
            "maximal_safe_traits": engine.list_traits(traits),
            "realizable_action_interior": engine.list_actions(actions),
            "interior_counit_preserved": (actions & ~allowed) == 0,
            "permission_granted": False, "execution_authority": "NONE",
        }
    if name == "athena_category_adjunction_inverse":
        return engine.inverse_report(args["observed_actions"])
    if name == "athena_category_adjunction_certify":
        return deepcopy(_certified_finite_basis())
    raise KeyError(name)


def resource_value() -> dict:
    return {
        "artifact": VERSION, "status": "CANDIDATE_MANUAL_READ_ONLY",
        "tools": sorted(NAMES), "resource": RESOURCE["uri"],
        "traits": list(TRAITS), "actions": sorted(ACTIONS),
        "adjunction_law": "F(S) SUBSET U IFF S SUBSET G(U)",
        "distinct_inverse_types": ["exact_fibre", "inclusion_minimal_cover", "right_adjoint"],
        "automatic_activation": False, "write_authority": "NONE",
        "authority": "NONE", "empirical_identity_inference": False,
        "dependencies": ["ATHENA.CATEGORY_INVERSION.V1"],
    }


def install_category_adjunction() -> None:
    """Register V2 only when explicitly called from application package init."""
    from . import dispatch, protocol, unified_manifest, runtime_integrity_surface
    from .server import Server
    from .validate import validate

    if getattr(Server, "_category_adjunction_v2_installed", False):
        return
    if NAMES & {t["name"] for t in protocol.TOOLS}:
        raise ValueError("CATEGORY_ADJUNCTION_V2_NAMESPACE_COLLISION")
    protocol.TOOLS.extend(TOOLS)
    previous_call = Server.call_tool

    def call(self, name, arguments):
        if name in NAMES:
            validate(SCHEMAS[name], arguments)
            return invoke(name, arguments)
        return previous_call(self, name, arguments)

    Server.call_tool = call
    previous_handle = dispatch.handle

    def handle(server, message):
        method, params = message.get("method"), message.get("params") or {}
        if method == "resources/read" and params.get("uri") == RESOURCE["uri"]:
            return server.result(message.get("id"), {
                "contents": [{"uri": RESOURCE["uri"],
                              "mimeType": "application/json",
                              "text": json.dumps(resource_value(), sort_keys=True)}]
            })
        result = previous_handle(server, message)
        if method == "resources/list" and isinstance(result, dict) and "result" in result:
            rows = result["result"].setdefault("resources", [])
            if not any(row.get("uri") == RESOURCE["uri"] for row in rows):
                rows.append(dict(RESOURCE))
        return result

    dispatch.handle = handle
    previous_manifest = unified_manifest.build_unified_manifest

    def manifest(server):
        value = previous_manifest(server)
        value.setdefault("organs", {})["category_adjunction_v2"] = {
            "artifact": VERSION, "tools": sorted(NAMES), "resource": RESOURCE["uri"],
            "relation": "AUTHORED_NONCAUSAL_TRAIT_ACTION",
            "law": "F(S) SUBSET U IFF S SUBSET G(U)",
            "v1_unchanged": True, "auto_activation": False,
            "effect_authority": "NONE", "native_promotion": False,
        }
        return value

    unified_manifest.build_unified_manifest = manifest
    dispatch.build_unified_manifest = manifest
    runtime_integrity_surface.build_unified_manifest = manifest
    Server._category_adjunction_v2_installed = True


__all__ = ["TOOLS", "RESOURCE", "invoke", "install_category_adjunction"]
