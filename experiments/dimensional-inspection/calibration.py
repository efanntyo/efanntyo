"""Exact finite synthetic pitch-interval study, checked against the real C++ CLI."""
from fractions import Fraction as F
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CASES = [('robust_pass', F(2), F(3,2), F(1,2)),
         ('nominal_pass_sensitive', F(2), F(3,2), F(1,4)),
         ('nominal_fail_sensitive', F(5,2), F(15,8), F(0)),
         ('robust_fail', F(3), F(3,2), F(1,8))]
LOW, NOMINAL, HIGH = F(3,8), F(1,2), F(5,8)


def study(binary):
    rows = []
    for name, x, y, tolerance in CASES:
        # Independent rational oracle: intersection of each axis's permissible pitch.
        accepted_low = max((x-tolerance)/4, (y-tolerance)/3)
        accepted_high = min((x+tolerance)/4, (y+tolerance)/3)
        classification = ('all_pass' if accepted_low <= LOW and HIGH <= accepted_high else
                          'all_fail' if max(LOW, accepted_low) > min(HIGH, accepted_high) else
                          'sensitive')
        samples = []
        for pitch in (LOW, NOMINAL, HIGH):
            expected = {'x_pixels':4, 'y_pixels':3, 'x_mm':float(4*pitch),
                        'y_mm':float(3*pitch),
                        'within_tolerance': abs(4*pitch-x) <= tolerance and abs(3*pitch-y) <= tolerance}
            result = subprocess.run([str(binary), str(ROOT/'rectangle.pgm'),
                *(str(float(v)) for v in (pitch,x,y,tolerance))], capture_output=True, text=True, timeout=5)
            if result.returncode != (0 if expected['within_tolerance'] else 1) or result.stderr:
                raise RuntimeError('CLI decision/diagnostic differs from rational oracle')
            observed = json.loads(result.stdout)
            if (observed != expected or type(observed.get('within_tolerance')) is not bool or
                    any(type(observed.get(k)) is not int for k in ('x_pixels','y_pixels'))):
                raise RuntimeError('CLI report differs from rational oracle')
            samples.append({'pitch':str(pitch), 'exit':result.returncode, 'report':observed})
        rows.append({'case':name,'expected_x':str(x),'expected_y':str(y),'tolerance':str(tolerance),
                     'accepted_pitch_interval':([str(accepted_low),str(accepted_high)] if accepted_low <= accepted_high else None),
                     'ideal_interval_classification':classification,'samples':samples})
    return {'synthetic':True,'pitch_interval':[str(LOW),str(HIGH)], 'nominal_pitch':str(NOMINAL),
            'cli_cases':12,'cases':rows}


def generate():
    with tempfile.TemporaryDirectory(prefix='inspection-calibration-') as directory:
        binary = Path(directory)/'inspect'
        subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Werror','-pedantic','-O2',
                        str(ROOT/'inspect.cpp'),'-o',str(binary)],check=True,timeout=30)
        return study(binary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    text = json.dumps(generate(),indent=2,allow_nan=False)+'\n'
    if args.check:
        if text != (ROOT/'calibration-output.json').read_text():
            raise RuntimeError('saved calibration evidence differs; no file replaced')
    else:
        print(text,end='')


if __name__ == '__main__':
    main()
