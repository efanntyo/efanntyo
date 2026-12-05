"""Original regression-matrix proposal, run only on the installed interpreter.

Inspect pinned ceval.c afabe1f23f86926b276c582ce94421b9f3bb09dc before
mapping these paths to current main. This is not a PR-build reproduction.
"""
import sys
import types


def optimized():
    pass


globals_dict = {}
nonoptimized = types.FunctionType(compile('pass', '<probe>', 'exec'), globals_dict)


def attempt(fn, args, kwargs):
    try:
        fn(*args, **kwargs)
    except TypeError:
        return 'TypeError'
    return 'ok'


print(sys.version.split()[0])
for label, fn in [('nonoptimized', nonoptimized), ('optimized', optimized)]:
    owner = fn.__globals__
    for case, args, kwargs, expected in [
        ('unpack-invalid-key', (), {1: 2}, 'TypeError'),
        ('delegated-keyword-binding', (), {'unexpected': 2}, 'TypeError'),
        ('delegated-positional-binding', (1,), {}, 'TypeError'),
        ('success', (), {}, 'ok'),
    ]:
        assert attempt(fn, args, kwargs) == expected
        before = sys.getrefcount(owner)
        for _ in range(1000):
            assert attempt(fn, args, kwargs) == expected
        delta = sys.getrefcount(owner) - before
        # Record observations; a patched build should keep every delta at zero.
        print(label, case, 'globals refcount delta:', delta)
