"""Run real witness CLI and inspect concrete synthetic field-presence claims."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from explain import verify

ROOT = Path(__file__).resolve().parent


def main():
    old = json.loads((ROOT/'fixtures/old.json').read_text())
    results = []
    with tempfile.TemporaryDirectory(prefix='contract-witness-') as directory:
        for fixture, status, count in [('breaking', 2, 3), ('additive', 0, 0)]:
            new_path = ROOT/f'fixtures/{fixture}.json'
            run = subprocess.run([sys.executable, str(ROOT/'explain.py'), str(ROOT/'fixtures/old.json'), str(new_path)],
                                 cwd=directory, capture_output=True, text=True, timeout=20)
            if run.returncode != status:
                raise ValueError('unexpected witness CLI status: ' + run.stderr)
            result = json.loads(run.stdout)
            verify(old, json.loads(new_path.read_text()), result)
            if len(result['witnesses']) != count:
                raise ValueError('unexpected witness count')
            if fixture == 'breaking':
                request = next(w for w in result['witnesses'] if w['kind'] == 'request_field_presence')
                response = next(w for w in result['witnesses'] if w['kind'] == 'response_field_presence')
                if request['payload'] != {'title': 'synthetic'} or request['checks']['missing_new_required'] != ['owner']:
                    raise ValueError('request counterexample differs')
                if response['payload'] != {'id': 'synthetic'} or response['checks']['missing_old_required'] != ['state']:
                    raise ValueError('response counterexample differs')
            results.append({'fixture': fixture, 'exit_status': run.returncode, 'explanation': result})
    print(json.dumps({'checks_passed': True, 'synthetic': True, 'results': results}, indent=2))


if __name__ == '__main__':
    main()
