"""Original AI-assisted non-finite correlation control; installed runtime only."""
import math
import platform
import statistics

print(platform.python_version(), platform.system())
for value in (math.nan, math.inf, -math.inf):
    r = statistics.correlation([1, 2, 3], [value, 2, 3])
    print(repr(value), 'isnan:', math.isnan(r),
          'minmax:', max(-1.0, min(1.0, r)), 'maxmin:', min(1.0, max(-1.0, r)))
