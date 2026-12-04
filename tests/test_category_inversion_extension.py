"""Isolated contract test for additive registration and existing-tool preservation."""
import json
import sys
import types
import unittest
from unittest.mock import patch

from athena_mcp import category_inversion_extension as ext


def fake_modules():
    protocol = types.ModuleType("athena_mcp.protocol")
    protocol.TOOLS = [{"name": "existing", "inputSchema": {"type": "object"}}]
    dispatch = types.ModuleType("athena_mcp.dispatch")
    dispatch.handle = lambda s, m: s.result(m.get("id"), {"resources": []}) if m.get("method") == "resources/list" else s.result(m.get("id"), {"already": True})
    unified = types.ModuleType("athena_mcp.unified_manifest")
    unified.build_unified_manifest = lambda s: {"organs": {"existing": {"authority": "retained"}}}
    integrity = types.ModuleType("athena_mcp.runtime_integrity_surface")
    integrity.build_unified_manifest = unified.build_unified_manifest
    servermod = types.ModuleType("athena_mcp.server")
    class Server:
        def call_tool(self, name, args):
            return {"old": name}
        def result(self, mid, value):
            return {"id": mid, "result": value}
    servermod.Server = Server
    validation = types.ModuleType("athena_mcp.validate")
    def validate(schema, value):
        if schema.get("additionalProperties") is False and (set(value) - set(schema.get("properties", {}))):
            raise ValueError("extra argument")
        if not all(k in value for k in schema.get("required", [])):
            raise ValueError("missing required")
    validation.validate = validate
    return {
        "athena_mcp.protocol": protocol, "athena_mcp.dispatch": dispatch,
        "athena_mcp.unified_manifest": unified,
        "athena_mcp.runtime_integrity_surface": integrity,
        "athena_mcp.server": servermod,
        "athena_mcp.validate": validation,
    }


class InstallerTests(unittest.TestCase):
    def test_exposes_live_tools_resources_and_manifest(self):
        with patch.dict(sys.modules, fake_modules()):
            from athena_mcp import protocol, dispatch, server, unified_manifest
            ext.install_category_inversion()
            names = {x["name"] for x in protocol.TOOLS}
            self.assertEqual(len(names), 9)
            s = server.Server()
            self.assertEqual(s.call_tool("existing", {}), {"old": "existing"})
            self.assertEqual(s.call_tool("athena_category_dual", {"mask": 1})["dual_mask"], 14)
            self.assertEqual(s.call_tool("athena_category_certify", {})["composition_checks"], 512)
            plan = s.call_tool("athena_persona_plan", {"text": "Derive a Python theorem"})
            self.assertEqual(plan["plan"]["mode"], "research")
            self.assertFalse(plan["state_saved"])
            self.assertEqual(s.call_tool("athena_character_inverse", {"actions": ["correct"]})["explanation_count"], 2)
            with self.assertRaises(ValueError):
                s.call_tool("athena_category_dual", {"mask": 1, "forbidden": True})
            r = dispatch.handle(s, {"id": 3, "method": "resources/list"})
            self.assertEqual(len(r["result"]["resources"]), 1)
            raw = dispatch.handle(s, {"id": 4, "method": "resources/read", "params": {"uri": ext.RESOURCE["uri"]}})
            self.assertFalse(json.loads(raw["result"]["contents"][0]["text"])["auto_activation"])
            manifest = unified_manifest.build_unified_manifest(s)
            self.assertIn("category_inversion", manifest["organs"])
            self.assertIn("existing", manifest["organs"])
            ext.install_category_inversion()
            self.assertEqual(len(protocol.TOOLS), 9)

    def test_refuses_collision_before_install(self):
        modules = fake_modules()
        modules["athena_mcp.protocol"].TOOLS.append(ext.TOOLS[0])
        with patch.dict(sys.modules, modules):
            with self.assertRaisesRegex(ValueError, "COLLISION"):
                ext.install_category_inversion()


if __name__ == "__main__":
    unittest.main()
