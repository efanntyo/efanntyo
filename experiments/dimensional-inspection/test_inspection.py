"""Real compiler/process checks; fixtures are synthetic and created in owned temp dirs."""
import json
import os
import sys
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent


def pgm(width=8, height=7, points=None):
    if points is None:
        points = {(x, y) for y in range(2, 5) for x in range(2, 6)}
    return f'P2\n# original synthetic raster\n{width} {height}\n1\n' + '\n'.join(
        ' '.join(str(int((x, y) in points)) for x in range(width)) for y in range(height)) + '\n'


class InspectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.binary = pathlib.Path(cls.temp.name) / 'inspect'
        subprocess.run(['g++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-pedantic',
                        '-O2', str(ROOT / 'inspect.cpp'), '-o', str(cls.binary)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def run_image(self, text=None, args=('0.5', '2', '1.5', '0')):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / 'input.pgm'
            path.write_text(pgm() if text is None else text)
            original = path.read_bytes()
            result = subprocess.run([str(self.binary), str(path), *args],
                                    text=True, capture_output=True, timeout=3)
            self.assertEqual(path.read_bytes(), original)
            return result

    def reject(self, **kwargs):
        result = self.run_image(**kwargs)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertEqual(result.stderr, 'Invalid input or unsupported silhouette\n')

    def test_calibrated_extent_includes_all_pixel_cells(self):
        r = self.run_image()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), dict(x_pixels=4, y_pixels=3, x_mm=2,
                                                  y_mm=1.5, within_tolerance=True))

    def test_out_of_tolerance_is_measured_failure(self):
        r = self.run_image(args=('0.5', '3', '1.5', '0.25'))
        self.assertEqual(r.returncode, 1)
        self.assertFalse(json.loads(r.stdout)['within_tolerance'])

    def test_inclusive_tolerance_boundary_and_both_axes(self):
        for args, code in [(('0.5', '2.25', '1.25', '0.25'), 0),
                           (('0.5', '2', '2', '0.25'), 1)]:
            with self.subTest(args=args):
                self.assertEqual(self.run_image(args=args).returncode, code)

    def test_translation_and_scale(self):
        points = {(x, y) for y in range(1, 4) for x in range(1, 5)}
        r = self.run_image(text=pgm(points=points), args=('2', '8', '6', '0'))
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)['x_mm'], 8)

    def test_each_border_and_empty_rejected(self):
        for points in [set(), {(0, 2)}, {(7, 2)}, {(2, 0)}, {(2, 6)}]:
            with self.subTest(points=points):
                self.reject(text=pgm(points=points))

    def test_rotated_noise_hole_multiple_objects_rejected(self):
        base = {(x, y) for y in range(2, 5) for x in range(2, 6)}
        for points in [{(3, 1), (2, 2), (3, 2), (4, 2), (3, 3)},
                       base | {(1, 1)}, base - {(3, 3)}, {(1, 1), (5, 5)}]:
            with self.subTest(points=points):
                self.reject(text=pgm(points=points))

    def test_malformed_and_unsupported_rasters(self):
        good = pgm()
        for text in ['', good.replace('P2', 'P5'), good.replace('8 7', '1001 7'),
                     good.replace('8 7', '-1 7'), good.replace('8 7', '8x 7'),
                     good.replace('\n1\n', '\n255\n', 1), good + '1',
                     good.rsplit(' ', 1)[0], good.replace('0 0', '2 0', 1)]:
            with self.subTest(text=text[:30]):
                self.reject(text=text)

    def test_invalid_numeric_parameters(self):
        for index, values in [(0, ['0', '-1', 'nan', 'inf', '1e309', '0.5junk']),
                              (1, ['0', '-2', 'nan']), (2, ['0', 'inf']),
                              (3, ['-1', 'nan', 'inf'])]:
            for value in values:
                args = ['0.5', '2', '1.5', '0']
                args[index] = value
                with self.subTest(args=args):
                    self.reject(args=args)

    def test_arithmetic_overflow_rejected(self):
        self.reject(args=('1e308', '2', '1.5', '0'))

    def test_missing_file_and_arguments(self):
        for args in [[], ['/nonexistent/synthetic.pgm', '0.5', '2', '1.5', '0']]:
            r = subprocess.run([str(self.binary), *args], text=True, capture_output=True, timeout=3)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, '')

    def test_nonregular_and_oversized_file(self):
        with tempfile.TemporaryDirectory() as directory:
            huge = pathlib.Path(directory) / 'huge.pgm'
            with huge.open('wb') as stream:
                stream.truncate(8*1024*1024+1)
            targets = [huge, pathlib.Path(directory)]
            if hasattr(os, 'mkfifo'):
                fifo = pathlib.Path(directory) / 'input.fifo'
                os.mkfifo(fifo)
                targets.append(fifo)
            for target in targets:
                with self.subTest(target=target.name):
                    r = subprocess.run([str(self.binary), str(target), '0.5', '2', '1.5', '0'],
                                       text=True, capture_output=True, timeout=3)
                    self.assertEqual(r.returncode, 2)
                    self.assertEqual(r.stdout, '')
            self.assertEqual(huge.stat().st_size, 8*1024*1024+1)

    def test_portable_demo_complete_output_and_caller_preservation(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = pathlib.Path(directory) / 'inspect'
            marker.write_text('caller-owned')
            r = subprocess.run([sys.executable, str(ROOT / 'demo.py')], cwd=directory,
                               text=True, capture_output=True, timeout=15)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout, (ROOT / 'demo-output.json').read_text())
            self.assertEqual(marker.read_text(), 'caller-owned')
            self.assertEqual(sorted(p.name for p in pathlib.Path(directory).iterdir()), ['inspect'])

    def test_comments_after_raster(self):
        self.assertEqual(self.run_image(text=pgm() + '# trailing comment\n').returncode, 0)


if __name__ == '__main__':
    unittest.main()
