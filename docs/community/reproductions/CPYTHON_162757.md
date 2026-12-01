# Custom rotator destination probe

Original issue: https://github.com/python/cpython/issues/162757, created 27 November 2026. The full issue and its existing comment were reviewed on 1 December. Its reference sketch is an issue-author proposal, not an accepted CPython patch. The sketch is not redistributed here; this portfolio adds only an original probe.

The source exported locally from the issue's Python code block had SHA-256 `41dfb706c14af01f0c14cc83a99866fdcc5f7861d757f494e4b1cd842a80474a`. Save that issue code as a local module containing `ReferenceFix`, then run:

```bash
python docs/community/reproductions/cpython-162757-rotator.py --reference /path/to/reference.py
```

Verified on Python 3.12.14/Linux: standard-library `RotatingFileHandler` passes `app.log.1.gz` to a custom rotator after the namer appends `.gz`; the issue sketch passes `app.log.rolling`. The original probe records callback arguments with one synthetic file and asserts both observed values. It does not implement compression, claim to reproduce native Windows locks, or execute current CPython main. The existing issue tests checked final filenames but not this callback boundary.

Public result: https://github.com/python/cpython/issues/162757#issuecomment-7310693421. The comment asks for source/destination and content regression coverage rather than claiming to fix rollover. CPython contribution guidance and the developer guide's AI guidance were read before submission; AI assistance was disclosed. Python's installed standard library is used as provided; no CPython implementation is vendored.
