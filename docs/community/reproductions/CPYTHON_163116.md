# urllib str-subclass compatibility — 4 December 2026

[Published comment](https://github.com/python/cpython/pull/163116#issuecomment-7410977331) at **19:06:19 WIB**, verified by browser reload and comment API as efanntyo. Original PR creation: `2026-12-03T21:58:53Z`; checked at 19:07 WIB on 4 December, within one month. Three commits and a core-member reply at 18:47 WIB supply recent activity and direct Python-backend testing relevance. No Trending or star-growth claim. The reviewer is weighing complexity/performance; this comment supplies a separate compatibility control without requesting faster review or disputing that trade-off. One required upstream check is failing.

Read the full linked issue #163115, PR description, all three file patches, five general comments, eight inline comments and five reviews returned by the API. Existing subclass tests use an empty subclass; earlier isinstance discussion does not test an overridden encode method. The suggestion is to retain old subclass dispatch by limiting the optimization to exact str if compatibility is intended, not to claim the optimization must be accepted.

Pinned head: [232bca0ad87b1118b8d3ea52f907e428b74c3ee0](https://github.com/python/cpython/commit/232bca0ad87b1118b8d3ea52f907e428b74c3ee0). The original AI-assisted harness checks the parse.py Git blob `55b136c92d9f3771eb4971810f0b5926feb76d54`, extracts the unchanged quote/quote_plus and new helper definitions, and runs them in a separate copy of installed urllib globals. No upstream implementation is redistributed. CPython retains its authorship and [PSF license/notices](https://github.com/python/cpython/blob/232bca0ad87b1118b8d3ea52f907e428b74c3ee0/LICENSE).

```bash
curl --fail --location https://raw.githubusercontent.com/python/cpython/232bca0ad87b1118b8d3ea52f907e428b74c3ee0/Lib/urllib/parse.py -o /tmp/cpython-parse.py
python3 docs/community/reproductions/cpython-163116-str-encode.py --source /tmp/cpython-parse.py
```

Python 3.12.16/Linux, a str subclass whose encode returns `b'custom value'`:

| Function / subclass content | Installed runtime | Pinned definitions |
| --- | --- | --- |
| quote / abc | custom%20value | abc |
| quote / a b | custom%20value | a%20b |
| quote_plus / abc | custom%20value | abc |
| quote_plus / a b | custom+value | a+b |

Ordinary `str('a b')` controls agree for both functions. The installed quote_plus chooses its space-replacement branch based on the original input, explaining the two host outputs. This is isolated definition-level evidence, not a full current-main/PR build, benchmark, upstream suite result or merged fix. No upstream implementation PR was opened while the design is under review.
