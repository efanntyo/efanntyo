"""Original method-level probe; no CPython implementation is redistributed."""
import argparse
import ast
import asyncio
import hashlib
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch
import asyncio.timeouts as timeouts


async def probe(expect_rejection):
    cm = asyncio.timeout(0)
    result = {}
    try:
        async with cm:
            deadline, handle = cm.when(), cm._timeout_handler
            try:
                cm.reschedule(float('nan'))
            except ValueError:
                result['nan_rejected'] = True
            else:
                result['nan_rejected'] = False
            result['deadline_unchanged'] = cm.when() == deadline
            result['same_handle'] = cm._timeout_handler is handle
            result['original_handle_cancelled'] = handle.cancelled()
            if expect_rejection:
                assert result == {'nan_rejected': True, 'deadline_unchanged': True,
                                  'same_handle': True, 'original_handle_cancelled': False}
                await asyncio.sleep(0)
    except TimeoutError:
        result['original_timeout_fired'] = True
    if expect_rejection:
        assert result['original_timeout_fired'] and cm.expired()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    args = parser.parse_args()
    data = args.source.read_bytes()
    blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    assert blob == '64290981f21382423e495e262ca91f1a9daf72a2', blob
    tree = ast.parse(data)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Timeout')
    method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'reschedule')
    namespace = {**vars(timeouts), 'math': math}
    exec(compile(ast.Module(body=[method], type_ignores=[]), str(args.source), 'exec'), namespace)
    host = asyncio.run(probe(False))
    with patch.object(timeouts.Timeout, 'reschedule', namespace['reschedule']):
        pinned = asyncio.run(probe(True))
    print(json.dumps({'python': sys.version.split()[0], 'host': host, 'pinned_method': pinned}, indent=2))


if __name__ == '__main__':
    main()
