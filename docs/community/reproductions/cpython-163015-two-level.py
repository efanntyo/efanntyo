"""Original AI-assisted two-level pstats collision fixture; installed runtime only."""
import copy
import platform
import pstats

print(platform.python_version(), platform.system())
for tuple_counts in (False, True):
    def count(n):
        return (n, n, float(n), float(n)) if tuple_counts else n
    a, b = ('a/caller.py', 1, 'run'), ('b/caller.py', 1, 'run')
    s = pstats.Stats()
    s.stats = {('a/target.py', 1, 'target'): (3, 3, 3., 3., {a: count(1), b: count(2)}),
               ('b/target.py', 1, 'target'): (7, 7, 7., 7., {a: count(3), b: count(4)})}
    s.strip_dirs()
    result = s.stats[('target.py', 1, 'target')]
    print('tuple format:', tuple_counts, 'totals:', result[:4],
          'caller:', result[4][('caller.py', 1, 'run')], 'expected:', count(10))
    once = copy.deepcopy(s.stats)
    s.strip_dirs()
    assert s.stats == once
