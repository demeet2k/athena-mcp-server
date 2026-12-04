"""Unit and live MCP tests for optional category adjunction V2 registration."""
import json
import tempfile
import unittest

from athena_mcp import dispatch, protocol, unified_manifest
from athena_mcp.server import Server
from athena_mcp.category_adjunction_extension_v2 import (
    install_category_adjunction, NAMES, RESOURCE, invoke,
)


class CategoryAdjunctionV2ExtensionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        install_category_adjunction()

    def test_four_unique_discoverable_tools(self):
        actual = [t["name"] for t in protocol.TOOLS]
        self.assertEqual(len(actual), len(set(actual)))
        self.assertEqual(len(NAMES), 4)
        self.assertTrue(NAMES <= set(actual))

    def test_left_right_adjunction_consistency(self):
        forward = invoke("athena_category_adjunction_forward", {"traits": ["humility"]})
        right = invoke("athena_category_adjunction_right", {"allowed_actions": forward["action_image"]})
        self.assertIn("humility", right["maximal_safe_traits"])
        self.assertTrue(forward["closure_unit_preserved"])
        self.assertTrue(right["interior_counit_preserved"])
        self.assertFalse(right["permission_granted"])

    def test_observed_inverse_is_not_exact_in_general(self):
        result = invoke("athena_category_adjunction_inverse", {"observed_actions": ["correct"]})
        self.assertEqual(result["exact_fibre_count"], 0)
        self.assertEqual(result["inclusion_minimal_cover_count"], 2)
        self.assertFalse(result["identity_inference"])
        self.assertEqual(result["execution_authority"], "NONE")

    def test_certificate_full_finite_check(self):
        cert = invoke("athena_category_adjunction_certify", {})
        self.assertEqual(cert["ntraits"], 9)
        self.assertEqual(cert["nactions"], 24)
        self.assertGreater(cert["adjunction_pair_checks"], 20000)

    def test_exact_certificate_reuse_does_not_share_mutable_result(self):
        from athena_mcp.category_adjunction_extension_v2 import _certified_finite_basis
        first = invoke("athena_category_adjunction_certify", {})
        original = first["adjunction_pair_checks"]
        first["adjunction_pair_checks"] = -1
        first["laws"].append("INVALID_TEST_INSERTION")
        second = invoke("athena_category_adjunction_certify", {})
        self.assertEqual(second["adjunction_pair_checks"], original)
        self.assertNotIn("INVALID_TEST_INSERTION", second["laws"])
        self.assertEqual(_certified_finite_basis.cache_info().maxsize, 1)

    def test_idempotent_install(self):
        n = len(protocol.TOOLS)
        install_category_adjunction()
        self.assertEqual(n, len(protocol.TOOLS))

    def test_real_rpc_tools_resources_manifest_and_validation(self):
        with tempfile.TemporaryDirectory() as td:
            server = Server(td + "/state.sqlite")
            rpc = lambda i, method, params={}: dispatch.handle(server, {
                "jsonrpc": "2.0", "id": i, "method": method, "params": params,
            })
            names = {t["name"] for t in rpc(1, "tools/list")["result"]["tools"]}
            self.assertTrue(NAMES <= names)
            uris = {x["uri"] for x in rpc(2, "resources/list")["result"]["resources"]}
            self.assertIn(RESOURCE["uri"], uris)
            source = json.loads(rpc(3, "resources/read", {"uri": RESOURCE["uri"]})["result"]["contents"][0]["text"])
            self.assertEqual(source["authority"], "NONE")
            self.assertFalse(source["automatic_activation"])
            tool = rpc(4, "tools/call", {"name": "athena_category_adjunction_forward", "arguments": {"traits": ["humility"]}})
            self.assertFalse(tool["result"]["isError"], tool)
            self.assertIn("correct", tool["result"]["structuredContent"]["action_image"])
            bad = rpc(5, "tools/call", {"name": "athena_category_adjunction_forward", "arguments": {"traits": ["unknown_trait"]}})
            self.assertTrue(bad["result"]["isError"])
            bad2 = rpc(6, "tools/call", {"name": "athena_category_adjunction_forward", "arguments": {"traits": [], "grant": True}})
            self.assertTrue(bad2["result"]["isError"])
            manifest = unified_manifest.build_unified_manifest(server)
            self.assertIn("category_adjunction_v2", manifest["organs"])
            self.assertIn("category_inversion", manifest["organs"])
            server.store.close()


if __name__ == "__main__":
    unittest.main()
