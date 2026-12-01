import importlib.util
import json
import argparse
import numpy as np

def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
parser=argparse.ArgumentParser(description='Verify the pinned PR #53 recognized-token boundary')
parser.add_argument('--base',required=True)
parser.add_argument('--candidate',required=True)
args=parser.parse_args()
base=load('base',args.base)
fast=load('fast',args.candidate)
corpus=[['a'],['b'],['c']]
x=fast.BM25Okapi(corpus);y=base.BM25Okapi(corpus)
assert x._use_c_accel, 'C acceleration was not available; this test does not reproduce the target path'
np.testing.assert_allclose(x.get_scores(['a']*512),y.get_scores(['a']*512),rtol=1e-5)
try:x.get_scores(['a']*513)
except IndexError as e: print(json.dumps({'accelerated':True,'known_tokens':513,'error':str(e)}))
else:raise AssertionError('Expected IndexError at the fixed buffer boundary')
x._use_c_accel=False
np.testing.assert_allclose(x.get_scores(['a']*513),y.get_scores(['a']*513),rtol=1e-10)
assert len(x.get_scores(['absent']*600))==3
print(json.dumps({'fallback_513':'matches base','unknown_only_600':'three zero scores','numpy':np.__version__}))
