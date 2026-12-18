import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from contract_diff import compare
from explain import explain
from finite_domain import evaluate

ROOT = Path(__file__).resolve().parent


class FiniteDomainTests(unittest.TestCase):
    def test_complete_universe_matches_saved_evidence_and_closed_form_totals(self):
        report = evaluate()
        self.assertEqual(report, json.loads((ROOT / 'finite-domain-output.json').read_text()))
        self.assertEqual(report['cases_checked'], (1 + 8 * 8) ** 2)
        self.assertEqual(report['gate_counts']['no_modeled_breaking'], 3 ** 6 + 64 + 1)
        self.assertEqual(report['witnesses_checked'], 2 * (3 * 4 * 4 * 8 * 8) + 64)
        self.assertEqual(report['finding_counts']['request_requirement_added'], 3072)
        self.assertEqual(report['finding_counts']['response_guarantee_removed'], 3072)

    def test_semantic_and_witness_mutants_are_detected(self):
        def dropped(old, new):
            r = compare(old, new); r['findings'] = []; r['modeled_breaking_count'] = 0
            return r
        def typed_count(old, new):
            r = compare(old, new)
            if r['modeled_breaking_count'] == 1: r['modeled_breaking_count'] = True
            return r
        for classifier in (lambda old, new: compare(new, old), dropped, typed_count):
            with self.subTest(classifier=classifier), self.assertRaisesRegex(ValueError, 'classification'):
                evaluate(classifier=classifier)
        def bad_witness(old, new):
            r = copy.deepcopy(explain(old, new))
            for w in r['witnesses']:
                if w['kind'] == 'operation_presence': w['new_operation_present'] = 0
                else: w['payload'][r['report']['findings'][w['finding_index']]['field']] = 'synthetic'
            return r
        with self.assertRaisesRegex(ValueError, 'witness'): evaluate(explainer=bad_witness)
        def bad_field(old, new):
            r = copy.deepcopy(explain(old, new))
            for w in r['witnesses']:
                if 'payload' in w:
                    w['payload'][r['report']['findings'][w['finding_index']]['field']] = 'synthetic'
            return r
        with self.assertRaisesRegex(ValueError, 'field witness'): evaluate(explainer=bad_field)

    def test_real_cli_is_portable_and_corrupted_evidence_fails_without_rewrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [sys.executable, str(ROOT / 'finite_domain.py')]
            run = subprocess.run(cmd, cwd=tmp, text=True, capture_output=True, timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(run.stderr, '')
            self.assertEqual(run.stdout, (ROOT / 'finite-domain-output.json').read_text())
            lab = Path(tmp) / 'lab'
            shutil.copytree(ROOT, lab, ignore=shutil.ignore_patterns('__pycache__'))
            path = lab / 'finite-domain-output.json'
            r = json.loads(path.read_text()); r['cases_checked'] = False
            path.write_text(json.dumps(r)); before = path.read_bytes()
            bad = subprocess.run([sys.executable, str(lab / 'finite_domain.py')], cwd=tmp,
                                 text=True, capture_output=True, timeout=30)
            self.assertNotEqual(bad.returncode, 0)
            self.assertEqual(bad.stdout, '')
            self.assertIn('saved finite-domain evidence differs', bad.stderr)
            self.assertEqual(path.read_bytes(), before)


if __name__ == '__main__': unittest.main()
