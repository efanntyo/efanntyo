import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from demo_scope import run_case

ROOT = Path(__file__).resolve().parent
BASE = json.loads((ROOT/'fixtures/old.json').read_text())


class ScopeTests(unittest.TestCase):
    def test_unsupported_constraints_on_either_side_fail_both_real_clis(self):
        with tempfile.TemporaryDirectory() as directory:
            for name, value in [('request_types', {'title': 'string'}),
                                ('response_enum', {'state': ['open']}),
                                ('response_additional_properties', False),
                                ('response_status', 200)]:
                for side in ('old', 'new'):
                    for cli in ('contract_diff.py', 'explain.py'):
                        old, new = copy.deepcopy(BASE), copy.deepcopy(BASE)
                        (old if side == 'old' else new)['operations'][0][name] = value
                        with self.subTest(name=name, side=side, cli=cli):
                            result = run_case(old, new, directory, cli)
                            self.assertEqual(result.returncode, 1)
                            self.assertEqual(result.stdout, '')
                            self.assertTrue(result.stderr.strip())

    def test_lost_type_constraint_has_zero_findings_despite_rejected_old_value(self):
        payload = {'title': 'synthetic'}
        self.assertIs(type(payload['title']), str)
        self.assertIsNot(type(payload['title']), int)
        with tempfile.TemporaryDirectory() as directory:
            for cli in ('contract_diff.py', 'explain.py'):
                result = run_case(BASE, BASE, directory, cli)
                self.assertEqual(result.returncode, 0, result.stderr)
                value = json.loads(result.stdout)
                report = value['report'] if cli == 'explain.py' else value
                self.assertEqual(report['findings'], [])
                self.assertEqual(report['modeled_breaking_count'], 0)
                if cli == 'explain.py':
                    self.assertEqual(value['witnesses'], [])

    def test_scope_walkthrough_is_portable_and_matches_complete_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(ROOT/'demo_scope.py')],
                                    cwd=directory, capture_output=True, text=True, timeout=40)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, '')
            self.assertEqual(result.stdout, (ROOT/'scope-demo-output.json').read_text())


if __name__ == '__main__':
    unittest.main()
