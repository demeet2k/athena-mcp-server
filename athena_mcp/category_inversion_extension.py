"""Additive read-only MCP installer for ATHENA.CATEGORY_INVERSION.V1.

Lives in the executable runtime, registers tools/resources/manifest without
replacing prior authority, prompts, observation state, or executable tools.
No automatic persona activation or higher-priority instruction mutation.
"""
from __future__ import annotations

import json

from .character_persona import AthenaEngine
from .category_inversion import (
    Arrow, BooleanCategory, TRAITS, ACTIONS, ROLE_DUAL, VERSION,
    character_policy, certify_duality, dual_arrow, dual_role,
    forward_traits, inverse_actions, perspective_view,
)

RESOURCE = {
    "uri": "athena://character/category-inversion/v1",
    "name": "Athena character/category inversion V1",
    "mimeType": "application/json",
    "description": "Exact finite perspective dual; ambiguous authored trait/action reverse relation. Read only.",
}


def _tool(name, description, properties, required):
    return {
        "name": name, "description": description,
        "inputSchema": {"type": "object", "properties": properties,
                        "required": required, "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "openWorldHint": False},
    }


_MASK = {"type": "integer", "minimum": 0, "maximum": 15}
_NAMES = {"type": "array", "maxItems": 32,
          "items": {"type": "string", "minLength": 1}, "uniqueItems": True}
TOOLS = [
    _tool("athena_category_dual", "Compute exact four-perspective complement and a KC15 projection with explicit empty-set loss.",
          {"mask": _MASK}, ["mask"]),
    _tool("athena_category_arrow_dual", "Apply complement functor to a valid arrow C->C^op, preserving typed endpoints and an explicit inverse.",
          {"src": _MASK, "dst": _MASK, "opposite": {"type": "boolean"}}, ["src", "dst"]),
    _tool("athena_category_certify", "Exhaustively check identities, composition and involution of the finite 16-object Boolean category and its opposite.",
          {}, []),
    _tool("athena_character_forward", "Map supplied fictional character traits to authored algorithmic capabilities; neither model weights nor tool permissions change.",
          {"traits": _NAMES}, ["traits"]),
    _tool("athena_character_inverse", "Find all inclusion-minimal authored trait sets covering observed capabilities; ambiguity is retained and psychological attribution is NOT asserted.",
          {"actions": _NAMES}, ["actions"]),
    _tool("athena_character_dual_role", "Swap complementary fictional character facets as a declared involution, not a logical negation.",
          {"role": {"type": "string", "enum": sorted(ROLE_DUAL)}}, ["role"]),
    _tool("athena_character_policy", "Read mode-specific character/algorithm policy for optional application integration; no live persona activation or execution effects.",
          {"mode": {"type": "string", "enum": ["guardian", "repair", "companion", "research", "storyteller", "explorer"]}}, []),
    _tool("athena_persona_plan", "Compile a read-only, non-persistent turn plan from Athena v1 character engine; does not generate text or mutate LLM/system policy.",
          {"text": {"type": "string", "minLength": 1, "maxLength": 12000}}, ["text"]),
]
NAMES = frozenset(t["name"] for t in TOOLS)
SCHEMAS = {t["name"]: t["inputSchema"] for t in TOOLS}
CERTIFICATE = certify_duality()


def invoke(name: str, arguments: dict) -> dict:
    if name == "athena_category_dual":
        return perspective_view(arguments["mask"])
    if name == "athena_category_arrow_dual":
        c = BooleanCategory(arguments.get("opposite", False))
        arrow = Arrow(arguments["src"], arguments["dst"])
        target, mapped = dual_arrow(c, arrow)
        _, inverse = dual_arrow(target, mapped)
        return {"version": VERSION, "status": "DERIVED",
                "source_category": "P([4])^op" if c.is_opposite else "P([4])",
                "target_category": "P([4])^op" if target.is_opposite else "P([4])",
                "source_arrow": {"src": arrow.src, "dst": arrow.dst},
                "dual_arrow": {"src": mapped.src, "dst": mapped.dst},
                "double_dual_arrow": {"src": inverse.src, "dst": inverse.dst},
                "reversible": inverse == arrow, "execution_authority": "NONE"}
    if name == "athena_category_certify":
        return dict(CERTIFICATE)
    if name == "athena_character_forward":
        return forward_traits(arguments["traits"])
    if name == "athena_character_inverse":
        return inverse_actions(arguments["actions"])
    if name == "athena_character_dual_role":
        return dual_role(arguments["role"])
    if name == "athena_character_policy":
        return character_policy(arguments.get("mode", "research"))
    if name == "athena_persona_plan":
        return {"version": VERSION, "status": "AUTHOR_SELECTED_NONPERSISTENT_TURN_PLAN",
                "plan": AthenaEngine().plan(arguments["text"]).as_dict(),
                "generation_performed": False, "state_saved": False,
                "execution_authority": "NONE"}
    raise KeyError(name)


def resource_value() -> dict:
    return {"artifact": VERSION, "mode": "MANUAL_READ_ONLY",
            "certification": CERTIFICATE,
            "perspectives": ["EARTH", "FIRE", "AIR", "WATER"],
            "traits": list(TRAITS), "actions": sorted(ACTIONS),
            "tools": sorted(NAMES), "character_facet_pairs": len(ROLE_DUAL) // 2,
            "laws": ["OPPOSITE_CATEGORY_NOT_NAIVE_ARROW_INVERSE",
                     "FUNCTOR_COMPLEMENT_INVERSION_EXACT_ONLY_IN_KC16",
                     "TRAIT_TO_ACTION_RELATION_NOT_CAUSAL_OR_BIJECTIVE",
                     "PERSONA_NOT_SYSTEM_INSTRUCTIONS_OR_REAL_EMBODIMENT",
                     "NO_NATIVE_PROMOTION_OR_EFFECT_AUTHORITY"],
            "execution_authority": "NONE", "auto_activation": False}


def install_category_inversion() -> None:
    """Install into current Server/dispatch/manifest once; no cross-organ rewrites."""
    from . import dispatch, protocol, unified_manifest, runtime_integrity_surface
    from .server import Server
    from .validate import validate

    if getattr(Server, "_athena_category_inversion_v1_installed", False):
        return
    existing = {t["name"] for t in protocol.TOOLS}
    if existing & NAMES:
        raise ValueError("ATHENA_CATEGORY_TOOL_NAMESPACE_COLLISION")
    protocol.TOOLS.extend(TOOLS)
    previous_call = Server.call_tool

    def call(self, name, arguments):
        if name in NAMES:
            validate(SCHEMAS[name], arguments)
            return invoke(name, arguments)
        return previous_call(self, name, arguments)

    Server.call_tool = call
    previous_dispatch = dispatch.handle

    def handle(server, message):
        method = message.get("method")
        params = message.get("params") or {}
        uri = params.get("uri")
        if method == "resources/read" and uri == RESOURCE["uri"]:
            return server.result(message.get("id"), {"contents": [{
                "uri": uri, "mimeType": "application/json",
                "text": json.dumps(resource_value(), ensure_ascii=False, sort_keys=True),
            }]})
        result = previous_dispatch(server, message)
        if method == "resources/list" and isinstance(result, dict) and "result" in result:
            rs = result["result"].setdefault("resources", [])
            if not any(row.get("uri") == uri for row in rs):
                rs.append(dict(RESOURCE))
        return result

    dispatch.handle = handle
    previous_manifest = unified_manifest.build_unified_manifest

    def manifest(server):
        result = previous_manifest(server)
        result.setdefault("organs", {})["category_inversion"] = {
            "artifact": VERSION, "tools": sorted(NAMES),
            "resource": RESOURCE["uri"], "orientation": "PURE_FINITE_DUAL_FUNCTOR",
            "character_mapping": "AUTHORED_MANY_TO_MANY_RELATION",
            "runtime_certificate": dict(CERTIFICATE),
            "auto_activation": False, "execution_authority": "NONE",
            "native_promotion": False,
        }
        return result

    unified_manifest.build_unified_manifest = manifest
    dispatch.build_unified_manifest = manifest
    runtime_integrity_surface.build_unified_manifest = manifest
    Server._athena_category_inversion_v1_installed = True


__all__ = ["TOOLS", "RESOURCE", "invoke", "install_category_inversion"]
