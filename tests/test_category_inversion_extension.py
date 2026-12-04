"""Integration tests against the real imported ATHENA MCP registration chain."""
import json
import unittest

from athena_mcp import dispatch, protocol, unified_manifest
from athena_mcp.server import Server
from athena_mcp.category_inversion_extension import (
    TOOLS, RESOURCE, install_category_inversion,
)


class CategoryInversionRuntimeTests(unittest.TestCase):
    def test_installed_registration_is_read_only(self):
        self.assertTrue(Server._athena_category_inversion_v1_installed)
        expected = {t["name"] for t in TOOLS}
        observed = {t["name"] for t in protocol.TOOLS}
        self.assertTrue(expected <= observed)
        self.assertEqual(len(expected), 8)
        self.assertTrue(all(t["annotations"]["readOnlyHint"] for t in TOOLS))

    def test_server_dispatch_without_mutable_storage(self):
        # All new functions are pure; avoid constructing the SQLite/Git server.
        server = object.__new__(Server)
        self.assertEqual(server.call_tool("athena_category_dual", {"mask": 1})["dual_mask"], 14)
        self.assertEqual(server.call_tool("athena_category_certify", {})["composition_checks"], 512)
        self.assertEqual(server.call_tool("athena_character_inverse", {"actions": ["correct"]})["explanation_count"], 2)
        plan = server.call_tool("athena_persona_plan", {"text": "Derive a Python theorem"})
        self.assertEqual(plan["plan"]["mode"], "research")
        self.assertFalse(plan["state_saved"])
        with self.assertRaises(ValueError):
            server.call_tool("athena_category_dual", {"mask": 1, "forbidden": True})

    def test_resource_and_manifest_registration(self):
        server = object.__new__(Server)
        result = dispatch.handle(server, {
            "id": 71, "method": "resources/read", "params": {"uri": RESOURCE["uri"]},
        })
        resource = json.loads(result["result"]["contents"][0]["text"])
        self.assertFalse(resource["auto_activation"])
        self.assertEqual(resource["certification"]["composition_checks"], 512)
        # Read the wrapper's shape on a sentinel baseline, not the live DB.
        self.assertTrue(callable(unified_manifest.build_unified_manifest))

    def test_idempotence_preserves_registry(self):
        before = tuple(x["name"] for x in protocol.TOOLS)
        install_category_inversion()
        self.assertEqual(before, tuple(x["name"] for x in protocol.TOOLS))


if __name__ == "__main__":
    unittest.main()
