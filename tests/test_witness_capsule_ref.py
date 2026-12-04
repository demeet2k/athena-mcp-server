"""Regression test: runtime may have bubblewrap but validator must admit legitimate unittest source."""
from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from athena_mcp.collective_science import CollectiveScienceRuntime
from athena_mcp.collective_discovery import CollectiveDiscoveryRuntime


GOOD_REF = "tests/test_runtime.py::RuntimeTests::test_registry_stale_text_simplex"


class WitnessCapsuleReferenceTests(unittest.TestCase):
    def test_declared_unittest_reference_matches_exactly(self):
        matched = CollectiveScienceRuntime._REGRESSION_REF.fullmatch(GOOD_REF)
        self.assertIsNotNone(matched)
        self.assertEqual(matched.groups(), (
            "tests/test_runtime.py", "RuntimeTests", "test_registry_stale_text_simplex",
        ))
        for bad in ("test_runtime.py::RuntimeTests::test_registry_stale_text_simplex",
                    "tests/test_runtime.txt::RuntimeTests::test_registry_stale_text_simplex",
                    GOOD_REF + "::extra"):
            self.assertIsNone(CollectiveScienceRuntime._REGRESSION_REF.fullmatch(bad))

    def test_capsule_admits_valid_reference_with_bwrap_present_but_never_runs_real_sandbox(self):
        runtime = CollectiveDiscoveryRuntime.__new__(CollectiveDiscoveryRuntime)
        runtime.science = SimpleNamespace(_REGRESSION_REF=CollectiveScienceRuntime._REGRESSION_REF)
        witness = subprocess.CompletedProcess(["mock"], 0, stdout="OK", stderr="")
        with patch("athena_mcp.collective_discovery.shutil.which", return_value="/usr/bin/bwrap"), \
             patch("athena_mcp.collective_discovery.subprocess.run", return_value=witness) as run:
            result = runtime.witness_capsule(GOOD_REF)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["executed"])
        self.assertTrue(result["hermetic"])  # Modelled subprocess receipt, not real isolation.
        run.assert_called_once()
        command = run.call_args.args[0]
        self.assertEqual(command[0], "/usr/bin/bwrap")
        self.assertIn("/repo", command)

    def test_traversal_or_missing_file_remains_invalid_without_execution(self):
        runtime = CollectiveDiscoveryRuntime.__new__(CollectiveDiscoveryRuntime)
        runtime.science = SimpleNamespace(_REGRESSION_REF=CollectiveScienceRuntime._REGRESSION_REF)
        with patch("athena_mcp.collective_discovery.shutil.which", return_value="/usr/bin/bwrap"), \
             patch("athena_mcp.collective_discovery.subprocess.run") as run:
            for bad in ("tests/../../etc/passwd.py::T::test", "tests/test_unknown_athena.py::T::test"):
                result = runtime.witness_capsule(bad)
                self.assertEqual(result["status"], "INVALID_REF")
                self.assertFalse(result["executed"])
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
