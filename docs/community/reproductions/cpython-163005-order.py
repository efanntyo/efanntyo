"""Original AI-assisted pinned-method probe; not a full PR-build execution."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import unittest

parser = argparse.ArgumentParser()
parser.add_argument('--source', type=Path, required=True)
args = parser.parse_args()
raw = args.source.read_bytes()
assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == '6f6dcafb2d747fb411fe56e187a85e4d1fd682df'
tree = ast.parse(raw.decode('utf-8'))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'TestProgram')
methods = [n for n in cls.body if isinstance(n, ast.FunctionDef)
           and n.name in ('_parse_args', '_getParentArgParser')]
namespace = {'argparse': argparse}
exec(compile(ast.Module(body=methods, type_ignores=[]), '<PR163005 methods>', 'exec'), namespace)
Probe = type('Probe', (), {n.name: namespace[n.name] for n in methods})
for default in (0, 1, 2):
    for argv in ([], ['-v'], ['-vv'], ['-q'], ['-q', '-v'], ['-v', '-q'], ['-q', '-vv']):
        state = dict(verbosity=default, failfast=False, catchbreak=False,
                     buffer=False, testNamePatterns=[])
        host = unittest.TestProgram.__new__(unittest.TestProgram)
        host.__dict__.update(state)
        host._getParentArgParser().parse_args(argv, host)
        candidate = Probe()
        candidate.__dict__.update(state)
        candidate._parse_args(candidate._getParentArgParser(), argv)
        print(json.dumps({'default': default, 'argv': argv,
                          'host_312': host.verbosity, 'pinned_methods': candidate.verbosity}))
