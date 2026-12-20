"""Finite synthetic protocol: construction-based oracle, real compiled CLI, no third-party data."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
ORIGINS = ((1, 1), (3, 2), (7, 6))
SIZES = tuple((w, h) for w in (1, 2, 4, 7) for h in (1, 3, 5))
PITCHES = (Fraction(1, 4), Fraction(1, 2), Fraction(2))
WIDTH, HEIGHT = 16, 14


def render(points):
    return f'P2\n{WIDTH} {HEIGHT}\n1\n' + '\n'.join(
        ' '.join('1' if (x, y) in points else '0' for x in range(WIDTH))
        for y in range(HEIGHT)) + '\n'


def rectangles():
    for w, h in SIZES:
        for x, y in ORIGINS:
            for pitch in PITCHES:
                points = {(x+i, y+j) for i in range(w) for j in range(h)}
                # Oracle comes from requested construction, never a bounding-box scan.
                mx, my = w*pitch, h*pitch
                gates = [('nominal', mx, my, Fraction(0), True),
                         ('inclusive', mx+pitch/2, my+pitch/2, pitch/2, True),
                         ('x_outside', mx+pitch, my, pitch/2, False),
                         ('y_outside', mx, my+pitch, pitch/2, False)]
                for name, nx, ny, tolerance, accepted in gates:
                    yield dict(id=f'{w}x{h}@{x},{y}/{pitch}/{name}', category=name,
                               points=points, pitch=pitch, nx=nx, ny=ny, tolerance=tolerance,
                               expected=dict(x_pixels=w, y_pixels=h, x_mm=float(mx),
                                             y_mm=float(my), within_tolerance=accepted),
                               exit=0 if accepted else 1)


def rejections():
    base = {(x, y) for x in range(3, 7) for y in range(3, 6)}
    fixtures = {'empty': set(), 'left_border': {(0, 2)}, 'right_border': {(15, 2)},
                'top_border': {(2, 0)}, 'bottom_border': {(2, 13)},
                'noise': base | {(1, 1)}, 'hole': base - {(4, 4)},
                'separate_objects': {(2, 2), (10, 10)},
                'diamond': {(5, 3), (4, 4), (5, 4), (6, 4), (5, 5)}}
    for name, points in fixtures.items():
        for pitch in PITCHES:
            yield dict(id=f'{name}/{pitch}', category=name, points=points, pitch=pitch,
                       nx=Fraction(1), ny=Fraction(1), tolerance=Fraction(0), expected=None, exit=2)


def check_measurement(actual, expected):
    if type(actual) is not dict or actual.keys() != expected.keys():
        raise ValueError('measurement keys differ')
    for key in ('x_pixels', 'y_pixels'):
        if type(actual[key]) is not int or actual[key] != expected[key]:
            raise ValueError('wrong pixel extent')
    for key in ('x_mm', 'y_mm'):
        if type(actual[key]) not in (int, float) or not math.isfinite(actual[key]):
            raise ValueError('non-finite or non-numeric dimension')
        if actual[key] != expected[key]:
            raise ValueError('wrong calibrated extent')
    if type(actual['within_tolerance']) is not bool or actual['within_tolerance'] != expected['within_tolerance']:
        raise ValueError('wrong tolerance gate')


def evaluate(binary, directory):
    records, counts = [], Counter()
    max_error = 0.0
    image = directory / 'case.pgm'
    for case in [*rectangles(), *rejections()]:
        content = render(case['points']).encode('ascii')
        image.write_bytes(content)
        args = [str(float(case[key])) for key in ('pitch', 'nx', 'ny', 'tolerance')]
        run = subprocess.run([str(binary), str(image), *args], capture_output=True,
                             text=True, timeout=5)
        if run.returncode != case['exit']:
            raise ValueError(f"{case['id']}: incorrect exit {run.returncode}")
        report = None
        if case['expected'] is None:
            if run.stdout or run.stderr != 'Invalid input or unsupported silhouette\n':
                raise ValueError(f"{case['id']}: invalid input emitted a report or wrong error")
        else:
            if run.stderr:
                raise ValueError(f"{case['id']}: unexpected stderr")
            report = json.loads(run.stdout)
            check_measurement(report, case['expected'])
            max_error = max(max_error, abs(report['x_mm']-case['expected']['x_mm']),
                            abs(report['y_mm']-case['expected']['y_mm']))
        if image.read_bytes() != content:
            raise ValueError('input was modified')
        records.append(dict(id=case['id'], category=case['category'], args=args,
                            input_sha256=hashlib.sha256(content).hexdigest(),
                            expected_exit=case['exit'], observed_exit=run.returncode,
                            expected_report=case['expected'], observed_report=report))
        counts[case['category']] += 1
    transcript = json.dumps(records, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    summary = dict(protocol_version=1, canvas_pixels=[WIDTH, HEIGHT],
                   rectangle_sizes=[list(size) for size in SIZES], origins=[list(p) for p in ORIGINS],
                   mm_per_pixel=[str(p) for p in PITCHES],
                   geometry_calibration_combinations=len(SIZES)*len(ORIGINS)*len(PITCHES),
                   checked_process_cases=len(records), cases_by_category=dict(sorted(counts.items())),
                   expected_exit_counts=dict(sorted(Counter(str(r['expected_exit']) for r in records).items())),
                   max_absolute_dimension_error_mm=max_error,
                   ordered_trace_sha256=hashlib.sha256(transcript).hexdigest(),
                   all_inputs_unchanged=True)
    return summary, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--check', action='store_true', help='recompute and compare the entire saved summary')
    group.add_argument('--trace', action='store_true', help='emit every case, fixture hash, argument and expected/actual report')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='inspection-evaluation-') as directory:
        directory = Path(directory)
        binary = directory / 'inspect'
        subprocess.run(['g++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-pedantic', '-O2',
                        str(ROOT / 'inspect.cpp'), '-o', str(binary)], check=True)
        summary, records = evaluate(binary, directory)
    rendered = json.dumps(summary, indent=2, allow_nan=False) + '\n'
    # Full text comparison also detects bool/int/float substitutions in saved evidence.
    if args.check and (ROOT / 'evaluation-output.json').read_text() != rendered:
        raise ValueError('saved evaluation differs; no evidence overwritten')
    print(json.dumps(records, indent=2, allow_nan=False) if args.trace else rendered, end='' if not args.trace else '\n')


if __name__ == '__main__':
    main()
