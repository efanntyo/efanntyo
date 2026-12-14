"""Run real CLI gates from an isolated working directory on synthetic fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def main():
    results = []
    with tempfile.TemporaryDirectory(prefix='contract-demo-') as directory:
        for fixture, status, count in [('breaking', 2, 3), ('additive', 0, 0)]:
            run = subprocess.run([sys.executable, str(ROOT / 'contract_diff.py'),
                                  str(ROOT / 'fixtures/old.json'), str(ROOT / f'fixtures/{fixture}.json')],
                                 cwd=directory, text=True, capture_output=True, timeout=20)
            if run.returncode != status:
                raise ValueError('unexpected CLI exit status: ' + run.stderr)
            report = json.loads(run.stdout)
            if report['modeled_breaking_count'] != count:
                raise ValueError('unexpected modeled finding count')
            if fixture == 'breaking' and {r['code'] for r in report['findings']} != {
                    'operation_removed', 'request_requirement_added', 'response_guarantee_removed'}:
                raise ValueError('missing directional finding')
            results.append({'fixture': fixture, 'exit_status': run.returncode, 'report': report})
    print(json.dumps({'checks_passed': True, 'synthetic': True, 'results': results}, indent=2))


if __name__ == '__main__':
    main()
