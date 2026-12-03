"""Original AI-assisted sentinel checks, with optional pinned entry-method substitution."""
import argparse
import ast
import asyncio
import contextlib
import hashlib
import json
from pathlib import Path
import platform
import textwrap

parser = argparse.ArgumentParser()
parser.add_argument('--source', type=Path, required=True)
args = parser.parse_args()
raw = args.source.read_bytes()
EXPECTED_BLOB = 'f1502e778be6eaab2a3437c93cccc60f383fb6c6'
assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == EXPECTED_BLOB


def sync_control(cleanup):
    sentinel = AttributeError('synthetic user generator error')
    @contextlib.contextmanager
    def manager():
        if not cleanup:
            raise sentinel
        try:
            yield
        finally:
            raise sentinel
    try:
        with manager():
            pass
    except AttributeError as error:
        assert error is sentinel
    else:
        raise AssertionError('User exception was lost')


async def async_control(cleanup):
    sentinel = AttributeError('synthetic async generator error')
    @contextlib.asynccontextmanager
    async def manager():
        if not cleanup:
            raise sentinel
        try:
            yield
        finally:
            raise sentinel
    try:
        async with manager():
            pass
    except AttributeError as error:
        assert error is sentinel
    else:
        raise AssertionError('User exception was lost')


original_sync = contextlib._GeneratorContextManager.__enter__
original_async = contextlib._AsyncGeneratorContextManager.__aenter__
try:
    for phase in ['installed_host', 'pinned_entry_methods']:
        if phase == 'pinned_entry_methods':
            lines = raw.decode('utf-8').splitlines()
            for name, method in [('_GeneratorContextManager', '__enter__'),
                                 ('_AsyncGeneratorContextManager', '__aenter__')]:
                class_start = next(i for i, line in enumerate(lines) if line.startswith('class ' + name + '('))
                start = next(i for i in range(class_start, len(lines))
                             if lines[i].startswith(('    def ' + method + '(', '    async def ' + method + '(')))
                next_method = '__exit__' if method == '__enter__' else '__aexit__'
                end = next(i for i in range(start + 1, len(lines))
                           if lines[i].startswith(('    def ' + next_method + '(', '    async def ' + next_method + '(')))
                # Parse exact method text only: the host cannot parse main's lazy-import syntax.
                entry = ast.parse(textwrap.dedent('\n'.join(lines[start:end]))).body[0]
                namespace = {}
                exec(compile(ast.Module(body=[entry], type_ignores=[]), '<pinned entry method>', 'exec'), namespace)
                setattr(getattr(contextlib, name), method, namespace[method])
        for cleanup in (False, True):
            sync_control(cleanup)
            asyncio.run(async_control(cleanup))
        print(json.dumps({'phase': phase, 'python': platform.python_version(),
                          'same_error_identity': True, 'sync_async_cases': 4,
                          'full_pr_module': False}))
finally:
    contextlib._GeneratorContextManager.__enter__ = original_sync
    contextlib._AsyncGeneratorContextManager.__aenter__ = original_async
