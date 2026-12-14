import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contract_diff import compare, validate

ROOT = Path(__file__).resolve().parent


def contract(request=('a',), response=('id',)):
    return {'schema_version': 1, 'operations': [{'method': 'POST', 'path': '/x',
            'request_required': list(request), 'response_required': list(response)}]}


class ContractChangeTests(unittest.TestCase):
    def test_request_and_response_directions_have_opposite_guarantee_effects(self):
        report = compare(contract(), contract(('a', 'b'), ()))
        self.assertEqual(report['modeled_breaking_count'], 2)
        self.assertEqual([(r['code'], r['field']) for r in report['findings']],
                         [('request_requirement_added', 'b'), ('response_guarantee_removed', 'id')])
        reverse = compare(contract(('a', 'b'), ()), contract())
        self.assertEqual(reverse['modeled_breaking_count'], 0)
        self.assertEqual({r['code'] for r in reverse['findings']},
                         {'request_requirement_removed', 'response_guarantee_added'})

    def test_removed_and_added_operations_are_not_conflated(self):
        new = contract(); new['operations'][0]['method'] = 'PUT'
        report = compare(contract(), new)
        self.assertEqual([(r['code'], r['modeled_breaking']) for r in report['findings']],
                         [('operation_removed', True), ('operation_added', False)])
        self.assertEqual(compare(contract(), {'schema_version': 1, 'operations': []})['modeled_breaking_count'], 1)

    def test_equivalent_ordering_and_empty_contract_have_no_findings(self):
        a = contract(('b', 'a'), ('state', 'id')); b = contract(('a', 'b'), ('id', 'state'))
        self.assertEqual(compare(a, b)['findings'], [])
        empty = {'schema_version': 1, 'operations': []}
        self.assertEqual(compare(empty, empty)['findings'], [])
        self.assertIn('no runtime/OpenAPI', compare(a, b)['scope'])

    def test_unknown_structures_and_schema_versions_fail_closed(self):
        for bad in [None, [], {}, dict(contract(), schema_version=True), dict(contract(), schema_version=1.0),
                    dict(contract(), schema_version=2), dict(contract(), operations={}),
                    dict(contract(), security=[]), {'openapi': '3.1.0', 'paths': {}}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError): validate(bad)

    def test_operation_keys_methods_paths_and_field_names_validated(self):
        for field, value in [('method', None), ('method', 'post'), ('method', []),
                             ('path', 'https://example.invalid/x'), ('path', '/x?q=1'), ('path', '/x y'),
                             ('request_required', 'a'), ('request_required', ['a', 'a']),
                             ('response_required', ['nested.id']), ('response_required', [True])]:
            bad = contract(); bad['operations'][0][field] = value
            with self.subTest(field=field,value=value), self.assertRaises(ValueError): validate(bad)
        for operation in [None, {}, dict(contract()['operations'][0], status=200)]:
            with self.assertRaises(ValueError): validate(dict(contract(), operations=[operation]))
        bad = contract(); bad['operations'] *= 2
        with self.assertRaises(ValueError): validate(bad)

    def test_invalid_later_operation_and_either_side_cannot_return_partial_report(self):
        bad = contract(); bad['operations'].append(None)
        for left, right in [(contract(), bad), (bad, contract())]:
            with self.assertRaises(ValueError): compare(left, right)

    def test_findings_stable_sorted_and_inputs_not_modified(self):
        old = contract(); new = contract(('z', 'b', 'a'), ())
        saved = copy.deepcopy((old, new))
        report = compare(old, new)
        self.assertEqual([r['field'] for r in report['findings']], ['b', 'z', 'id'])
        self.assertEqual((old, new), saved)
        self.assertEqual(report, compare(old, new))

    def test_cli_invalid_duplicate_json_or_missing_file_has_no_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'bad.json'
            for text in ['{', '{"schema_version":1,"schema_version":1,"operations":[]}',
                         json.dumps(dict(contract(), operations=[None])), '{"openapi":"3.1.0","paths":{}}']:
                path.write_text(text)
                run = subprocess.run([sys.executable, str(ROOT/'contract_diff.py'), str(ROOT/'fixtures/old.json'), str(path)],
                                     cwd=directory, text=True, capture_output=True, timeout=20)
                self.assertEqual(run.returncode, 1, run.stderr)
                self.assertEqual(run.stdout, '')
                self.assertIn('Contract check failed', run.stderr)
            path.unlink()
            run = subprocess.run([sys.executable, str(ROOT/'contract_diff.py'), str(path), str(path)],
                                 cwd=directory, text=True, capture_output=True, timeout=20)
            self.assertEqual(run.returncode, 1); self.assertEqual(run.stdout, '')

    def test_real_portable_demo_exercises_both_exit_statuses_and_input_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            run = subprocess.run([sys.executable, str(ROOT/'demo.py')], cwd=directory,
                                 text=True, capture_output=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout, (ROOT/'demo-output.json').read_text())
        output = json.loads(run.stdout)
        self.assertEqual([x['exit_status'] for x in output['results']], [2, 0])
        import hashlib
        for row in output['results']:
            self.assertEqual(row['report']['inputs_sha256']['new'], hashlib.sha256(
                (ROOT/f"fixtures/{row['fixture']}.json").read_bytes()).hexdigest())


if __name__ == '__main__':
    unittest.main()
