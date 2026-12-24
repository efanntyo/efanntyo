"""Verify real legacy/named-stream CLIs before printing a compact summary."""
import json
from pathlib import Path
import subprocess
import sys
from policy_comparison import digest

ROOT = Path(__file__).resolve().parent


def cli(*arguments):
    return subprocess.run([sys.executable, str(ROOT / 'estimate_replications.py'), *arguments],
                          capture_output=True, text=True, timeout=60)


def collect():
    reports = []
    rows = []
    for stream in (None, 0, 1):
        result = cli(*([] if stream is None else ['--noise-stream', str(stream)]))
        if result.returncode != 0 or result.stderr:
            raise ValueError('replication CLI failed')
        report = json.loads(result.stdout)
        config = report['configuration']
        if stream is None:
            saved = (ROOT / 'estimate_replication_results.json').read_text(encoding='utf-8')
            if result.stdout != saved or 'noise_stream' in config:
                raise ValueError('historical complete report changed')
        elif type(config.get('noise_stream')) is not int or config['noise_stream'] != stream:
            raise ValueError('selected stream not honored')
        if (config['seeds'] != list(range(30)) or config['error_replicates'] != 5
                or config['technicians'] != [1, 2, 3] or config['amplitudes'] != [.25, .5]
                or len(report['runs']) != 30 or len(report['summary']) != 6
                or any(r['workload_count'] != 30 for r in report['summary'])):
            raise ValueError('default cohort or inference units changed')
        count = sum(len(r['scenarios']) for r in report['runs'])
        if count != 990:
            raise ValueError('scenario count changed')
        reports.append(report)
        rows.append({'stream': 'legacy' if stream is None else stream,
                     'scenario_count': count, 'full_report_sha256': digest(report)})
    for selected in reports[1:]:
        for old, new in zip(reports[0]['runs'], selected['runs']):
            if (old['seed'] != new['seed'] or old['workload_sha256'] != new['workload_sha256']
                    or digest(old['scenarios'][:3]) != digest(new['scenarios'][:3])
                    or any(s['actual_repair_minutes'] != old['scenarios'][0]['actual_repair_minutes']
                           for s in new['scenarios'])):
                raise ValueError('workload, perfect control or actual work changed')
    noisy = [digest([s['estimates_sha256'] for r in report['runs']
                    for s in r['scenarios'] if s['amplitude'] != 0]) for report in reports]
    if len(set(noisy)) != 3:
        raise ValueError('error namespaces did not produce distinct default draw sets')
    for value in ('-1', 'true'):
        result = cli('--noise-stream', value)
        if result.returncode != 2 or result.stdout or 'error:' not in result.stderr:
            raise ValueError('invalid selector was not rejected before JSON output')
    return {'checks_passed': True, 'synthetic': True, 'reports': rows,
            'total_scheduled_scenarios': 2970, 'workload_inference_units_per_report': 30,
            'historical_complete_stdout_preserved': True,
            'shared_workloads_perfect_controls_actual_repairs_preserved': True,
            'distinct_default_error_draw_sets': True,
            'invalid_cli_selectors_rejected': ['-1', 'true'],
            'limit': 'Same 30 workloads reused, not 90 independent workloads; distinct pseudorandom namespaces do not prove independence, convergence or draw adequacy.'}


def main():
    try:
        actual = collect()
        expected = json.loads((ROOT / 'noise_stream_demo_results.json').read_text(encoding='utf-8'))
        if digest(actual) != digest(expected):
            raise ValueError('complete walkthrough evidence differs')
        output = json.dumps(actual, indent=2, allow_nan=False)
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError) as error:
        print('Noise-stream walkthrough failed: ' + str(error), file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
