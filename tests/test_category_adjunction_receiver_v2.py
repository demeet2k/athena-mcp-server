"""Offline V2 consumer harness qualification; no provider or effect calls."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent.parent
SCRIPT = HERE / 'scripts' / 'adjunction_receiver_acceptance_v2.py'
SITE = Path(os.environ.get('ATHENA_V2_TEST_SITE', str(HERE)))


class AdjunctionV2ReceiverTests(unittest.TestCase):
    def test_isolated_local_site_receiver_passes_all_mcp_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = subprocess.run([sys.executable, str(SCRIPT), '--site', str(SITE),
                                '--output', str(Path(tmp) / 'receipt.json')],
                               cwd=tmp, capture_output=True, text=True, timeout=100)
            self.assertEqual(p.returncode, 0, p.stderr[-1800:])
            r = json.loads((Path(tmp) / 'receipt.json').read_text())
            self.assertEqual(r['status'], 'PASS')
            self.assertEqual((r['consumer']['passed'], r['consumer']['total']), (15, 15))
            self.assertEqual(r['scope'], 'CANDIDATE_INSTALLED_SITE_NOT_WHEEL')
            self.assertIsNone(r['wheel_sha256'])
            self.assertTrue(r['no_external_actions'])

    def test_site_cannot_masquerade_as_digest_pinned_wheel(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = subprocess.run([sys.executable, str(SCRIPT), '--site', str(SITE),
                                '--sha256', 'sha256:' + '0' * 64],
                               cwd=tmp, capture_output=True, text=True, timeout=20)
            self.assertEqual(p.returncode, 2)
            receipt = json.loads(p.stderr)
            self.assertEqual(receipt['status'], 'HOLD')
            self.assertIn('requires --wheel', receipt['error'])


if __name__ == '__main__':
    unittest.main()
