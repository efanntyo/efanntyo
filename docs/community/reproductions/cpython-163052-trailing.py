"""Original AI-assisted earlier-runtime trailing-empty shared-memory control."""
from multiprocessing.shared_memory import ShareableList
import platform

print(platform.python_version(), platform.system())
for value in ('', b''):
    for initial in ([42, value], [value]):
        original = ShareableList(initial)
        attached = None
        try:
            before = original.format
            attached = ShareableList(name=original.shm.name)
            assert list(attached) == initial
            original[-1] = 7
            expected = initial[:-1] + [7]
            assert list(original) == expected
            assert list(attached) == expected
            print(repr(initial), 'before:', before, 'after:', original.format,
                  'attached:', list(attached))
        finally:
            if attached is not None:
                attached.shm.close()
            original.shm.close()
            original.shm.unlink()
