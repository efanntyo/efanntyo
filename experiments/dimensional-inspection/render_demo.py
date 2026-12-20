"""Regenerate all CLI evidence before rendering six exact synthetic raster examples."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import evaluate

ROOT = Path(__file__).resolve().parent
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
SAMPLES = (
    ('4x3@3,2/1/2/nominal', 'Nominal dimensions'),
    ('4x3@3,2/1/2/inclusive', 'Inclusive tolerance boundary'),
    ('4x3@3,2/1/2/x_outside', 'X outside tolerance'),
    ('4x3@3,2/1/2/y_outside', 'Y outside tolerance'),
    ('hole/1/2', 'Hole in foreground'),
    ('diamond/1/2', 'Nonrectangular silhouette'),
)


def node(parent, tag, **attributes):
    return ET.SubElement(parent, '{'+NS+'}'+tag, {k.replace('_', '-'): str(v) for k, v in attributes.items()})


def text(parent, x, y, value, size=12, color='#243447', weight='normal'):
    element = node(parent, 'text', x=x, y=y, font_size=size, fill=color, font_weight=weight)
    element.text = value
    return element


def figure(records):
    cases = {case['id']: case for case in [*evaluate.rectangles(), *evaluate.rejections()]}
    by_id = {row['id']: row for row in records}
    if len(by_id) != len(records) or len(records) != 459:
        raise ValueError('incomplete or duplicate trace')
    root = ET.Element('{'+NS+'}svg', dict(width='760', height='1000', viewBox='0 0 760 1000', role='img'))
    root.set('aria-labelledby', 'title description')
    node(root, 'title', id='title').text = 'Synthetic dimensional inspection: six verified CLI outcomes'
    node(root, 'desc', id='description').text = (
        'Six binary rasters at 0.5 millimetres per cell: nominal and inclusive-boundary passes, '
        'X and Y tolerance failures, and rejected hole and diamond silhouettes. '
        'All 459 CLI cases are regenerated before rendering. This is not factory accuracy evidence.')
    node(root, 'rect', width=760, height=1000, fill='#f4f7fa')
    content = node(root, 'g', font_family='sans-serif')
    text(content, 24, 34, 'Synthetic inspection: measured and rejected', 23, weight='bold')
    text(content, 24, 60, 'Real C++ outputs | six examples from the complete 459-case check', 14)
    counts = Counter(row['observed_exit'] for row in records)
    text(content, 24, 84, f"{counts[0]} inside tolerance / {counts[1]} outside tolerance / {counts[2]} rejected inputs", 13)
    for index, (identity, title) in enumerate(SAMPLES):
        case, row = cases[identity], by_id[identity]
        raster = evaluate.render(case['points']).encode('ascii')
        if hashlib.sha256(raster).hexdigest() != row['input_sha256']:
            raise ValueError('raster and trace differ')
        if type(row['observed_exit']) is not int or row['observed_exit'] != case['exit']:
            raise ValueError('incorrect selected exit')
        expected_args = [str(float(case[key])) for key in ('pitch', 'nx', 'ny', 'tolerance')]
        if row['args'] != expected_args:
            raise ValueError('selected arguments differ')
        report = row['observed_report']
        if case['expected'] is None:
            if report is not None:
                raise ValueError('rejected input has dimensions')
        else:
            evaluate.check_measurement(report, case['expected'])
        x, y = 24+(index % 2)*370, 110+(index // 2)*280
        panel = node(content, 'g', id='sample-'+str(index+1), data_case=identity)
        node(panel, 'rect', x=x, y=y, width=342, height=264, rx=8, fill='#ffffff', stroke='#cbd5df')
        text(panel, x+14, y+24, title, 15, weight='bold')
        code = row['observed_exit']
        label, color = {0: ('inside tolerance', '#11623d'), 1: ('outside tolerance', '#9a3b09'),
                        2: ('invalid / unsupported', '#a12732')}[code]
        text(panel, x+14, y+44, f'exit {code} | {label}', 13, color, 'bold')
        grid = node(panel, 'g', id='raster-'+str(index+1))
        for cy in range(evaluate.HEIGHT):
            for cx in range(evaluate.WIDTH):
                foreground = (cx, cy) in case['points']
                node(grid, 'rect', x=x+14+10*cx, y=y+58+10*cy, width=10, height=10,
                     fill='#176b9b' if foreground else '#edf3f7', stroke='#cbd5df', stroke_width='0.4',
                     data_cell=f'{cx},{cy}', data_value=int(foreground))
        tx = x+190
        if report is None:
            text(panel, tx, y+80, 'No dimensions', 13, weight='bold')
            text(panel, tx, y+101, 'reported.', 13)
            text(panel, tx, y+135, 'Unsupported', 12)
            text(panel, tx, y+154, 'silhouette', 12)
        else:
            text(panel, tx, y+76, 'Actual X / Y', 12)
            text(panel, tx, y+98, f"{report['x_mm']:g} x {report['y_mm']:g} mm", 14, weight='bold')
            text(panel, tx, y+124, 'Nominal X / Y', 12)
            text(panel, tx, y+145, f"{float(case['nx']):g} x {float(case['ny']):g} mm", 13)
            text(panel, tx, y+170, f"Tolerance +/-{float(case['tolerance']):g} mm", 11)
        text(panel, tx, y+195, '0.5 mm / cell', 12)
        text(panel, x+14, y+220, '16 x 14 cells | blue=1, light=0', 12)
        text(panel, x+14, y+244, 'Full cell extent, no smoothing or discarded pixels', 11)
    text(content, 24, 960, 'Exact binary rasters only; no camera, subpixel or factory accuracy claim.', 12)
    text(content, 24, 982, 'Same-author finite evaluation. Open EVALUATION.md for protocol and complete trace.', 11)
    return ET.tostring(root, encoding='unicode', xml_declaration=False) + '\n'


def build():
    with tempfile.TemporaryDirectory(prefix='inspection-visual-') as directory:
        directory = Path(directory)
        binary = directory / 'inspect'
        subprocess.run(['g++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-pedantic', '-O2',
                        str(ROOT / 'inspect.cpp'), '-o', str(binary)], check=True)
        summary, records = evaluate.evaluate(binary, directory)
    if json.dumps(summary, indent=2, allow_nan=False)+'\n' != (ROOT/'evaluation-output.json').read_text():
        raise ValueError('saved evaluation differs; no figure emitted')
    return figure(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='recompute evidence and compare the saved SVG without replacing it')
    args = parser.parse_args()
    rendered = build()
    if args.check:
        if (ROOT/'inspection_demo.svg').read_text() != rendered:
            raise ValueError('saved SVG differs; no file overwritten')
        print('Verified 459 CLI cases and all six raster panels; saved SVG unchanged.')
    else:
        print(rendered, end='')


if __name__ == '__main__':
    main()
