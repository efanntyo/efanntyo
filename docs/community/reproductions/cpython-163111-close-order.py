"""Original AI-assisted redirect close/error control; pinned method on a 3.12 host."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('--source', type=Path, required=True)
args = parser.parse_args()
raw = args.source.read_bytes()
EXPECTED_BLOB = '63bbdb3dc5843f2ce05e5888ea22943825b12342'
assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == EXPECTED_BLOB
tree = ast.parse(raw.decode('utf-8'))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'HTTPRedirectHandler')
method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'http_error_302')
namespace = vars(urllib.request).copy()
exec(compile(ast.Module(body=[method], type_ignores=[]), '<pinned redirect method>', 'exec'), namespace)


class Body:
    def __init__(self):
        self.closed = False
        self.read_called = False
    def read(self):
        self.read_called = True
        raise EOFError('synthetic unreadable redirect body')
    def close(self):
        self.closed = True


for phase in ('installed_host', 'pinned_method'):
    body = Body()
    downstream = OSError('synthetic target open failure')
    class Opener:
        called = False
        def open(self, request, timeout):
            self.called = True
            assert body.closed
            raise downstream
    handler = urllib.request.HTTPRedirectHandler()
    handler.parent = Opener()
    request = urllib.request.Request('http://example.invalid/old')
    request.timeout = 1
    target = namespace['http_error_302'] if phase == 'pinned_method' else type(handler).http_error_302
    try:
        target(handler, request, body, 302, 'Found', {'location': '/new'})
    except Exception as error:
        print(json.dumps({'phase': phase, 'read_called': body.read_called, 'closed': body.closed,
                          'opened_target': handler.parent.called, 'error_type': type(error).__name__,
                          'same_downstream_error': error is downstream, 'full_pr_module': False}))
