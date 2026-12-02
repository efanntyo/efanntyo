"""Original, AI-assisted method-level probe; see CPYTHON_162972_FOLLOWUP.md."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import types


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True,
                        help='unmodified CPython v3.14.10 Lib/argparse.py')
    args = parser.parse_args()
    raw = args.source.read_bytes()
    blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    if blob != 'a106a718a995ba3174502a5d28bdc6a7a5e3e0da':
        parser.error('source does not match the pinned argparse.py Git blob')
    tree = ast.parse(raw.decode('utf-8'))
    formatter = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'HelpFormatter')
    method = next(n for n in formatter.body if isinstance(n, ast.FunctionDef)
                  and n.name == '_get_actions_usage_parts')
    namespace = {'SUPPRESS': argparse.SUPPRESS}
    exec(compile(ast.Module(body=[method], type_ignores=[]), '<pinned formatter method>', 'exec'), namespace)
    p = argparse.ArgumentParser(prog='demo')
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('a', nargs='?')
    group.add_argument('b', nargs='?')
    f = argparse.HelpFormatter('demo')
    f._theme = types.SimpleNamespace(summary_action='', reset='', summary_short_option='',
                                     summary_long_option='', summary_label='')
    f._is_long_option = lambda option: option.startswith('--')
    parts, split = namespace['_get_actions_usage_parts'](f, p._actions, p._mutually_exclusive_groups)
    assert parts == ['[-h]', '[a]', '[b]'], parts
    assert split == 1, split
    print(json.dumps({'host_python': sys.version.split()[0], 'source_blob': blob,
                      'parts': parts, 'positional_split': split, 'full_314_runtime': False}))


if __name__ == '__main__':
    main()
