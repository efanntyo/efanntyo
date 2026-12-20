"""Compile and verify real CLI outcomes without writing into the checkout or caller CWD."""
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent


def main():
    expected_pass = dict(x_pixels=4, y_pixels=3, x_mm=2, y_mm=1.5, within_tolerance=True)
    with tempfile.TemporaryDirectory(prefix='inspection-demo-') as directory:
        binary = Path(directory) / 'inspect'
        subprocess.run(['g++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-pedantic',
                        '-O2', str(ROOT / 'inspect.cpp'), '-o', str(binary)], check=True)
        image = ROOT / 'rectangle.pgm'
        original = image.read_bytes()
        results = []
        for name, args, code, report in [
            ('nominal', ['0.5', '2', '1.5', '0'], 0, expected_pass),
            ('outside_tolerance', ['0.5', '3', '1.5', '0.25'], 1,
             dict(expected_pass, within_tolerance=False)),
            ('invalid_calibration', ['0', '2', '1.5', '0'], 2, None),
        ]:
            run = subprocess.run([str(binary), str(image), *args], text=True,
                                 capture_output=True, timeout=5)
            if run.returncode != code:
                raise RuntimeError(f'{name}: unexpected exit')
            if report is None:
                if run.stdout or run.stderr != 'Invalid input or unsupported silhouette\n':
                    raise RuntimeError('invalid input emitted success or unexpected diagnostics')
            elif json.loads(run.stdout) != report or run.stderr:
                raise RuntimeError(f'{name}: wrong measurement')
            results.append(dict(case=name, exit=code, report=report))
        if image.read_bytes() != original:
            raise RuntimeError('fixture changed')
    print(json.dumps(dict(cases=results, fixture_unchanged=True), indent=2))


if __name__ == '__main__':
    main()
