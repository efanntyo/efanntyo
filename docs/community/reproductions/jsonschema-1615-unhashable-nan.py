"""Original helper-only regression probe. Upstream source is loaded, not redistributed."""
import ast
from collections.abc import Mapping, Sequence
import hashlib
import math
from pathlib import Path
import sys

PINS = {
    'base': ('c17aa66023580f5cdf901a11009984427c62f4d9', '2ead0d18d9ad3843aa34816f76ac2a4ddee386681c8a1d71006a022968e4759d'),
    'proposal': ('e4e7fdbff2a2edd3ae718a0b47ab0a5f0c260c25', '44aa1b7296ac39123898fb2ea0d1f911ed1bf4747e49cfc6ed4a1639bf311855'),
}
NAMES = {'equal', '_mapping_equal', '_sequence_equal', 'unbool', '_uniq_key', 'uniq'}

class UnhashableNaN(float):
    __hash__ = None


def load(path, expected):
    source = Path(path).read_bytes()
    assert hashlib.sha256(source).hexdigest() == expected
    functions = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in NAMES]
    assert len(functions) == len(NAMES)
    ns = {'Mapping': Mapping, 'Sequence': Sequence, 'math': math,
          '_TRUE': object(), '_FALSE': object(), '_UNSUPPORTED': object()}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), 'exec'), ns)
    return ns


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: python jsonschema-1615-unhashable-nan.py BASE_UTILS.py PROPOSAL_UTILS.py')
    print('Python', sys.version.split()[0])
    for (label, (revision, expected)), path in zip(PINS.items(), sys.argv[1:]):
        ns = load(path, expected)
        assert ns['uniq'](float('nan') for _ in range(100)) is True
        shared = float('nan')
        assert ns['uniq']([shared, shared]) is False
        for name, value in [('subclass', [UnhashableNaN('nan')]), ('nested', [[UnhashableNaN('nan')]])]:
            try:
                result = ns['uniq'](value)
            except TypeError as error:
                assert label == 'proposal'
                print(label, revision, name, type(error).__name__, str(error))
            else:
                assert label == 'base' and result is True
                print(label, revision, name, result)
