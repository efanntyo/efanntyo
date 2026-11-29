# Maintenance queue simulation

Compare one, two and three technicians using identical synthetic failure arrivals and repair durations. This connects Python automation and an electrical-engineering background without exposing company data.

![Synthetic maintenance queue comparison](comparison.svg)

```bash
cd experiments/maintenance
python simulate.py --seed 42
python -m unittest -v
python render_results.py
```

Python 3.11+; standard library only. `sample_results.json` contains the actual seed-42 output.

Model: 40 jobs with uniform arrival times during a 480-minute shift, uniform 10–40 minute service times, one shared first-come-first-served queue and identical technicians. Jobs are scheduled to completion even when service extends past shift end. Mean wait covers all admitted arrivals; utilization and completion counts are clipped to the shift. One job is not a full machine reliability model.

These are illustrative assumptions, not measured factory performance or a staffing recommendation. No preventive maintenance, travel, skills, spares, repeat failures or stochastic confidence intervals are modeled. Next milestone: multiple seeds, uncertainty intervals and a priority policy comparison.
