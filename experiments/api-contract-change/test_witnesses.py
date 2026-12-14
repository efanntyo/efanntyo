import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contract_diff import compare
from explain import explain, verify

ROOT = Path(__file__).resolve().parent
OLD = json.loads((ROOT/'fixtures/old.json').read_text())
NEW = json.loads((ROOT/'fixtures/breaking.json').read_text())


class WitnessTests(unittest.TestCase):
    def test_old_request_witness_satisfies_old_but_misses_new_owner(self):
        result = explain(OLD, NEW)
        witness = next(w for w in result['witnesses'] if w['kind']=='request_field_presence')
        self.assertEqual(witness['payload'], {'title': 'synthetic'})
        self.assertTrue(witness['checks']['old_required_satisfied'])
        self.assertFalse(witness['checks']['new_required_satisfied'])
        self.assertEqual(witness['checks']['missing_new_required'], ['owner'])
        self.assertEqual(result['report'], compare(OLD, NEW))

    def test_new_response_witness_satisfies_new_but_misses_old_state(self):
        witness = next(w for w in explain(OLD, NEW)['witnesses'] if w['kind']=='response_field_presence')
        self.assertEqual(witness['payload'], {'id': 'synthetic'})
        self.assertTrue(witness['checks']['new_required_satisfied'])
        self.assertFalse(witness['checks']['old_required_satisfied'])
        self.assertEqual(witness['checks']['missing_old_required'], ['state'])

    def test_removed_route_has_presence_proof_not_fabricated_http_payload(self):
        witness = explain(OLD, NEW)['witnesses'][0]
        self.assertEqual(witness, {'finding_index': 0, 'kind':'operation_presence',
                                  'old_operation_present':True, 'new_operation_present':False})
        self.assertNotIn('payload', witness)

    def test_additive_has_no_counterexamples_inputs_preserved_and_multiple_fields_covered(self):
        additive=json.loads((ROOT/'fixtures/additive.json').read_text())
        saved=copy.deepcopy((OLD,additive))
        result=explain(OLD,additive)
        self.assertEqual(result['witnesses'],[])
        self.assertTrue(verify(OLD,additive,result))
        self.assertEqual((OLD,additive),saved)
        more=copy.deepcopy(NEW);more['operations'][0]['request_required'].append('priority')
        report=explain(OLD,more)
        self.assertEqual(len(report['witnesses']),4)
        self.assertTrue(verify(OLD,more,report))

    def test_changed_payload_claim_direction_index_or_coverage_rejected(self):
        original=explain(OLD,NEW)
        request=next(i for i,w in enumerate(original['witnesses']) if w['kind']=='request_field_presence')
        for change in ['payload','claims','kind','index','missing','bool_claim','nonobject','payload_type','version']:
            bad=copy.deepcopy(original)
            if change=='payload':bad['witnesses'][request]['payload']['owner']='synthetic'
            elif change=='claims':bad['witnesses'][request]['checks']['new_required_satisfied']=True
            elif change=='kind':bad['witnesses'][request]['kind']='response_field_presence'
            elif change=='index':bad['witnesses'][request]['finding_index']=True
            elif change=='missing':bad['witnesses'].pop()
            elif change=='bool_claim':bad['witnesses'][request]['checks']['old_required_satisfied']=1
            elif change=='nonobject':bad['witnesses'][request]=None
            elif change=='payload_type':bad['witnesses'][request]['payload']=[]
            else:bad['witness_version']=True
            with self.subTest(change=change),self.assertRaises(ValueError):verify(OLD,NEW,bad)

    def test_real_cli_demo_and_invalid_manifest_have_expected_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            run=subprocess.run([sys.executable,str(ROOT/'demo_witnesses.py')],cwd=directory,
                               capture_output=True,text=True,timeout=30)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(run.stdout,(ROOT/'witness-demo-output.json').read_text())
            path=Path(directory)/'bad.json';path.write_text('{"openapi":"3.1.0","paths":{}}')
            failed=subprocess.run([sys.executable,str(ROOT/'explain.py'),str(ROOT/'fixtures/old.json'),str(path)],
                                  cwd=directory,capture_output=True,text=True,timeout=20)
            self.assertEqual(failed.returncode,1)
            self.assertEqual(failed.stdout,'')
            self.assertIn('Witness explanation failed',failed.stderr)


if __name__=='__main__':unittest.main()
