"""Verify rejection boundaries and a synthetic lost-constraint negative control."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def run_case(old, new, directory, cli):
    paths = [Path(directory)/name for name in ('old.json', 'new.json')]
    original = [json.dumps(value, sort_keys=True).encode() for value in (old, new)]
    for path, raw in zip(paths, original):
        path.write_bytes(raw)
    run = subprocess.run([sys.executable, str(ROOT/cli), *map(str, paths)],
                         cwd=directory, capture_output=True, text=True, timeout=20)
    if [path.read_bytes() for path in paths] != original:
        raise ValueError('checker changed an input')
    return run


def main():
    base = json.loads((ROOT/'fixtures/old.json').read_text())
    # Original synthetic constraints: these are deliberately NOT input formats.
    constraints = [('request_types', {'title': 'string'}),
                   ('response_enum', {'state': ['open', 'closed']}),
                   ('response_additional_properties', False),
                   ('response_status', 200)]
    rejections = []
    with tempfile.TemporaryDirectory(prefix='contract-scope-') as directory:
        for name, value in constraints:
            for side in ('old', 'new'):
                old, new = copy.deepcopy(base), copy.deepcopy(base)
                (old if side == 'old' else new)['operations'][0][name] = value
                for cli in ('contract_diff.py', 'explain.py'):
                    run = run_case(old, new, directory, cli)
                    if run.returncode != 1 or run.stdout or not run.stderr.strip():
                        raise ValueError('unsupported constraint did not fail closed')
                    rejections.append({'constraint': name, 'side': side, 'cli': cli,
                                       'exit_status': 1, 'report_emitted': False})
        # A tiny independent acceptance oracle proves the scope gap.
        # Same required keys, different accepted value types for title.
        payload = {'title': 'synthetic'}
        old_accepts = type(payload['title']) is str
        new_accepts = type(payload['title']) is int
        if not old_accepts or new_accepts:
            raise ValueError('synthetic type-change control failed')
        # Simulate a lossy external conversion which drops that type information.
        gates = []
        for cli in ('contract_diff.py', 'explain.py'):
            run = run_case(base, base, directory, cli)
            if run.returncode != 0 or run.stderr:
                raise ValueError('unchanged projection failed')
            result = json.loads(run.stdout)
            report = result['report'] if cli == 'explain.py' else result
            if report['modeled_breaking_count'] != 0 or report['findings']:
                raise ValueError('unexpected presence-only change')
            if cli == 'explain.py' and result['witnesses']:
                raise ValueError('unexpected presence witness')
            gates.append({'cli': cli, 'exit_status': 0, 'modeled_breaking_count': 0})
    print(json.dumps({'checks_passed': True, 'synthetic': True,
                     'rejections': rejections,
                     'lossy_projection_control': {'payload': payload,
                         'old_string_rule_accepts': old_accepts,
                         'new_integer_rule_accepts': new_accepts,
                         'normalized_gates': gates,
                         'runtime_compatibility_established': False}}, indent=2))


if __name__ == '__main__':
    main()
