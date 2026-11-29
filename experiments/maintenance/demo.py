"""Check the reproducible seed-42 walkthrough against the committed result."""
import json
from pathlib import Path
from simulate import events, simulate

ROOT = Path(__file__).parent

def main():
    jobs = events(seed=42)
    actual = {'seed': 42, 'horizon_minutes': 480, 'synthetic': True,
              'scenarios': [simulate(jobs, n) for n in (1, 2, 3)]}
    expected = json.loads((ROOT / 'sample_results.json').read_text())
    if actual != expected:
        raise AssertionError('Simulation output differs from the committed seed-42 example')
    print(json.dumps({'checks_passed': True, **actual}, indent=2))

if __name__ == '__main__':
    main()
