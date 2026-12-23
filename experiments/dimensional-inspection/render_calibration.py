"""Regenerate real CLI pitch evidence before rendering a deterministic SVG."""
import argparse
from fractions import Fraction
from html import escape
import json
from pathlib import Path
from calibration import generate

ROOT = Path(__file__).resolve().parent


def render():
    report = generate()
    text = json.dumps(report,indent=2,allow_nan=False)+'\n'
    if text != (ROOT/'calibration-output.json').read_text():
        raise RuntimeError('calibration evidence differs; no chart rendered')
    low, high = map(Fraction,report['pitch_interval'])
    def x(value):
        return 140+600*float((Fraction(value)-low)/(high-low))
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="660" viewBox="0 0 900 660">',
         '<title>Synthetic pitch sensitivity: ideal intervals and twelve checked CLI outcomes</title>',
         '<desc>Each row uses the same pitch axis. Blue intervals are ideal-model acceptance, circles are sampled actual CLI pass or fail. No physical calibration uncertainty estimate.</desc>',
         '<rect width="900" height="660" fill="white"/>',
         '<g font-family="sans-serif" fill="#17202a">',
         '<text x="30" y="30" font-size="20">Synthetic pitch sensitivity — verified C++ outcomes</text>',
         '<text x="30" y="53" font-size="13">Blue: ideal-model acceptable pitch. Green/red: sampled CLI pass/fail. Dashed: nominal pitch.</text>',
         '<text x="30" y="75" font-size="13">Shared supplied pitch: 3/8–5/8 mm/cell; chosen synthetic ±25%, not measured uncertainty.</text>']
    for i,row in enumerate(report['cases']):
        top=95+i*125; name=escape(row['case'])
        out.append(f'<text x="30" y="{top+15}" font-size="15">{name} | ideal: {escape(row["ideal_interval_classification"])}</text>')
        out.append(f'<text x="30" y="{top+34}" font-size="12">Expected X/Y: {row["expected_x"]}/{row["expected_y"]} mm; tolerance: {row["tolerance"]} mm</text>')
        out.append(f'<line x1="140" y1="{top+64}" x2="740" y2="{top+64}" stroke="#707b7c"/>')
        nominal=x(report['nominal_pitch'])
        out.append(f'<line x1="{nominal:g}" y1="{top+40}" x2="{nominal:g}" y2="{top+83}" stroke="#707b7c" stroke-dasharray="4 3"/>')
        interval=row['accepted_pitch_interval']
        if interval is not None:
            a,b=max(low,Fraction(interval[0])),min(high,Fraction(interval[1]))
            if a<=b:
                out.append(f'<line data-ideal="{name}" x1="{x(a):g}" y1="{top+48}" x2="{x(b):g}" y2="{top+48}" stroke="#2471a3" stroke-width="8" stroke-linecap="round"/>')
        else:
            out.append(f'<text x="765" y="{top+53}" font-size="12">No common pitch</text>')
        for sample in row['samples']:
            pitch=sample['pitch']; passed=sample['report']['within_tolerance']; color='#1e8449' if passed else '#b03a2e'
            out.append(f'<circle data-case="{name}" data-pitch="{pitch}" data-exit="{sample["exit"]}" cx="{x(pitch):g}" cy="{top+64}" r="6" fill="{color}"/>')
            out.append(f'<text x="{x(pitch):g}" y="{top+99}" text-anchor="middle" font-size="12">{pitch}: {"PASS" if passed else "FAIL"}</text>')
    out+=['<text x="30" y="625" font-size="12">Intervals use exact rational linear geometry; only the three shown pitches per row are executed.</text>',
          '<text x="30" y="645" font-size="12">No exhaustive floating-point, camera, perspective, subpixel or factory-accuracy claim.</text>', '</g></svg>']
    return '\n'.join(out)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args();svg=render()
    if args.check:
        if svg!=(ROOT/'calibration.svg').read_text():
            raise RuntimeError('saved calibration SVG differs; no file replaced')
        print('Verified 12 CLI cases and four ideal-model interval panels; saved SVG unchanged.')
    else:
        print(svg,end='')


if __name__=='__main__':main()
