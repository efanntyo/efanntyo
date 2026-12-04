"""Original compatibility probe; execute only hash-checked upstream functions."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import urllib.parse as host


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    args = parser.parse_args()
    data = args.source.read_bytes()
    digest = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    assert digest == '55b136c92d9f3771eb4971810f0b5926feb76d54', digest
    names = {'_ALWAYS_SAFE_STR', '_ASCII_ENCODINGS', '_str_quoter', '_quote_ascii', 'quote', 'quote_plus'}
    nodes = []
    for node in ast.parse(data).body:
        if (isinstance(node, ast.FunctionDef) and node.name in names or
            isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in node.targets)):
            nodes.append(node)
    namespace = vars(host).copy()
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(args.source), 'exec'), namespace)

    class Encoded(str):
        def encode(self, *args, **kwargs):
            return b'custom value'

    results = []
    for name in ('quote', 'quote_plus'):
        for value in (Encoded('abc'), Encoded('a b')):
            before, after = getattr(host, name)(value), namespace[name](value)
            expected = 'custom+value' if name == 'quote_plus' and ' ' in value else 'custom%20value'
            assert before == expected
            # quote_plus takes a different host branch when spaces are present.
            results.append({'function': name, 'input': str(value), 'host': before, 'pinned': after})
        assert getattr(host, name)('a b') == namespace[name]('a b')
    print(json.dumps({'python': sys.version.split()[0], 'cases': results}, indent=2))


if __name__ == '__main__':
    main()
