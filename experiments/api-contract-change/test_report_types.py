import copy
import json
from pathlib import Path
import unittest
from explain import explain, verify

ROOT=Path(__file__).resolve().parent
OLD=json.loads((ROOT/'fixtures/old.json').read_text())
BREAKING=json.loads((ROOT/'fixtures/breaking.json').read_text())
ADDITIVE=json.loads((ROOT/'fixtures/additive.json').read_text())


class ClassificationTypeTests(unittest.TestCase):
    def test_report_boolean_integer_and_float_substitutions_are_rejected(self):
        for name,new,path,value in [
            ('boolean policy',BREAKING,['policy_version'],True),
            ('float policy',BREAKING,['policy_version'],1.0),
            ('float count',BREAKING,['modeled_breaking_count'],3.0),
            ('integer true',BREAKING,['findings',0,'modeled_breaking'],1),
            ('float true',BREAKING,['findings',0,'modeled_breaking'],1.0),
            ('boolean zero count',ADDITIVE,['modeled_breaking_count'],False),
            ('integer false',ADDITIVE,['findings',0,'modeled_breaking'],0),
        ]:
            result=explain(OLD,new);node=result['report']
            for key in path[:-1]:node=node[key]
            node[path[-1]]=value
            with self.subTest(name=name),self.assertRaisesRegex(ValueError,'classification report differs'):
                verify(OLD,new,result)

    def test_genuine_json_roundtrip_and_dictionary_order_still_verify(self):
        for new in (BREAKING,ADDITIVE):
            result=json.loads(json.dumps(explain(OLD,new)))
            result['report']=dict(reversed(list(result['report'].items())))
            self.assertTrue(verify(OLD,new,result))
            # Correctly typed data must still match values/coverage, not just types.
            bad=copy.deepcopy(result);bad['report']['modeled_breaking_count']+=1
            with self.assertRaises(ValueError):verify(OLD,new,bad)


if __name__=='__main__':unittest.main()
