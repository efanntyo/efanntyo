"""Original bounded identity-lifetime probe, not a full jsonschema test-suite run."""
import ast
from collections.abc import Mapping, Sequence
import hashlib
import math
import sys
from urllib.request import urlopen

REVISIONS = {
    'main': ('python-jsonschema/jsonschema', 'c17aa66023580f5cdf901a11009984427c62f4d9'),
    'proposal': ('ETCaton/jsonschema', '91d99d2634c3d0ea72b7a0caaeb4afb8729a382d'),
}
EXPECTED_HASHES = {
    'c17aa66023580f5cdf901a11009984427c62f4d9': '2ead0d18d9ad3843aa34816f76ac2a4ddee386681c8a1d71006a022968e4759d',
    '91d99d2634c3d0ea72b7a0caaeb4afb8729a382d': '968ada4801175af4fb95967a962c286cf1f9cd367613c81fe9b64c81e1431a79',
}
NAMES = {'equal', '_mapping_equal', '_sequence_equal', 'unbool', '_uniq_key', 'uniq'}


def load(repository, revision):
    url = f'https://raw.githubusercontent.com/{repository}/{revision}/jsonschema/_utils.py'
    source = urlopen(url, timeout=30).read()
    assert hashlib.sha256(source).hexdigest() == EXPECTED_HASHES[revision]
    print(repository, revision, 'sha256', hashlib.sha256(source).hexdigest())
    functions = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in NAMES]
    assert len(functions) == len(NAMES)
    namespace = {'Mapping': Mapping, 'Sequence': Sequence, 'math': math,
                 '_TRUE': object(), '_FALSE': object(), '_UNSUPPORTED': object()}
    exec(compile(ast.Module(body=functions, type_ignores=[]), url, 'exec'), namespace)
    return namespace


print(sys.version.split()[0])
for label, (repo, revision) in REVISIONS.items():
    ns = load(repo, revision)
    # Source-side retention control: every NaN is distinct and stays alive.
    kept = [float('nan') for _ in range(100)]
    assert ns['uniq'](kept) is True
    shared = float('nan')
    assert ns['uniq']([shared, shared]) is False
    minimal = ns['uniq'](float('nan') for _ in range(100))
    print(label, 'minimal generator=', minimal)
    observed = []
    def fresh_values():
        for _ in range(100):
            value = float('nan')
            observed.append(id(value))  # IDs only, no ownership of the float
            yield value
    answer = ns['uniq'](fresh_values())
    print(label, 'retained list=True shared object=False; fresh generator=', answer,
          'consumed=', len(observed), 'distinct observed IDs=', len(set(observed)))
