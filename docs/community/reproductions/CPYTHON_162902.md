# CSV continuation regression coverage — 2 December 2026

[Published comment](https://github.com/python/cpython/pull/162902#issuecomment-7344731386), verified as efanntyo at 19:01:23 WIB. PR created `2026-12-01T01:09:35Z`; issue #162901 created `2026-12-01T01:02:00Z`. Full issue, open PR description, files, issue comments, inline comments and review submissions were read before posting; none contained this empty-continuation test. Alternative PR #162903 is closed/unmerged. PR #162902's Nov/Dec age check passes; current activity includes two Dec1 commits, awaiting-review status and 60 successful checks visible on Dec2. No Trending or star-growth claim.

The original [probe](cpython-162902-csv.py) uses only installed stdlib `csv` on Python 3.12.16/Linux. It checks eight combinations: CR/LF, strict/non-strict and empty/delimiter-start continuation. Run from the repository root:

```bash
python3 docs/community/reproductions/cpython-162902-csv.py
```

For `['a^' + newline, '', 'b']`, non-strict mode returns one field `a + newline + b`; strict mode raises `unexpected end of data`. Both newline values show the same behavior. The delimiter control `['a^' + newline, ',b', 'c,d']` returns two rows in both modes. [Recorded local output](cpython-162902-results.json).

The proposed regression expects the empty continuation to terminate the current record before `b`. Unlike the PR's nonempty continuation fixture, this guards resetting the parser state before testing the synthetic EOL marker. This is a test suggestion, not a built-patch verification or a new fix. No 3.16 runtime, full CPython build or PR-head test is claimed.

Primary source reviewed: [PR head 241c20c9a6219f1fed73180d6f504343c836fb6d](https://github.com/python/cpython/commit/241c20c9a6219f1fed73180d6f504343c836fb6d), changes to `Modules/_csv.c` and `Lib/test/test_csv.py`, base `6a663aae4dc61fbdbebc443451fb461c0b3837b5`. CPython/PSF retains upstream authorship; no implementation or upstream test file is vendored here. This original harness adds a distinct input/control matrix. [Contribution lifecycle](https://devguide.python.org/getting-started/pull-request-lifecycle/) and [AI guidance](https://devguide.python.org/getting-started/ai-tools/) were checked; AI assistance and runtime limits were disclosed publicly.
