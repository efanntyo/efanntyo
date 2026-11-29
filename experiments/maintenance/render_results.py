"""Render an exact SVG chart from the committed synthetic simulation output."""
import json
from pathlib import Path

ROOT = Path(__file__).parent
data = json.loads((ROOT / 'sample_results.json').read_text())
parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="460" viewBox="0 0 960 460" role="img" aria-labelledby="title desc">
<title id="title">Synthetic maintenance queue comparison</title>
<desc id="desc">Seed 42, 40 synthetic jobs over 480 minutes. Mean waiting times for one, two and three technicians.</desc>
<rect width="960" height="460" rx="24" fill="#102032"/>
<g font-family="Arial, sans-serif" fill="#edf5ff">
<text x="44" y="58" font-size="28" font-weight="700">What changes when repair capacity increases?</text>
<text x="44" y="92" font-size="17" fill="#a7bbce">Synthetic maintenance queue · seed 42 · 40 jobs · 480-minute shift</text>
<text x="44" y="140" font-size="15" fill="#a7bbce">TECHNICIANS</text>
<text x="218" y="140" font-size="15" fill="#a7bbce">MEAN WAIT / MINUTES</text>
<text x="740" y="140" font-size="15" fill="#a7bbce">FINISHED IN SHIFT</text>''']
maximum = max(r['mean_wait_minutes_all_arrivals'] for r in data['scenarios'])
for i, row in enumerate(data['scenarios']):
    y = 178 + i * 64
    wait = row['mean_wait_minutes_all_arrivals']
    width = wait / maximum * 370 if maximum else 0
    parts.append(f'''<text x="44" y="{y + 22}" font-size="24">{row['technicians']}</text>
<rect x="218" y="{y}" width="{width:.2f}" height="32" rx="6" fill="#4ed9bc"/>
<text x="{230 + width:.2f}" y="{y + 23}" font-size="21">{wait:.2f}</text>
<text x="740" y="{y + 23}" font-size="23">{row['completed_in_shift']} / {row['arrivals']}</text>''')
parts.append('''<text x="44" y="408" font-size="16" fill="#a7bbce">Identical arrivals and durations across scenarios. Mean wait includes service after shift end.</text>
<text x="44" y="434" font-size="16" fill="#a7bbce">Illustrative assumptions, not measured factory results or a staffing recommendation.</text>
</g></svg>''')
(ROOT / 'comparison.svg').write_text('\n'.join(parts))
