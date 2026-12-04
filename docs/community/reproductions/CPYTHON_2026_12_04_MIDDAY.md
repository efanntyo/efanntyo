# Active deadlines and SQLite count semantics — 4 December 2026

Both probes are original, AI-assisted portfolio contributions using synthetic inputs. Full issue bodies, linked PR patches, issue comments, inline comments and reviews were read before posting; CPython's [AI guidance](https://devguide.python.org/getting-started/ai-tools/index.html) was checked. Source inspection and narrow runtime controls are distinguished from full interpreter/PR-suite verification. No upstream implementation is redistributed here.

## Preserve the armed timeout on rejected reschedule

[Published comment](https://github.com/python/cpython/pull/163113#issuecomment-7403018712), **13:03:07 WIB**. PR created `2026-12-03T21:38:07Z`; checked within the one-month limit on 4 December around 13:06 WIB. Linked issue #163101 contains recent core-team discussion about NaN rejection; the new PR has workflow approvals pending. This is Python automation/cancellation-test relevance and current conversation, not a GitHub Trending or star-growth claim.

Pinned head: [da321791d9e69599d921cb03c415ffec5b69fb1c](https://github.com/python/cpython/commit/da321791d9e69599d921cb03c415ffec5b69fb1c). Reviewed the complete timeout test module and new diff: the new reschedule check follows disabling the timer, so it does not exercise preservation of an armed callback.

```bash
curl --fail --location https://raw.githubusercontent.com/python/cpython/da321791d9e69599d921cb03c415ffec5b69fb1c/Lib/asyncio/timeouts.py -o /tmp/cpython-timeouts.py
python3 docs/community/reproductions/cpython-163113-active-deadline.py --source /tmp/cpython-timeouts.py
```

The harness checks Git blob `64290981f21382423e495e262ca91f1a9daf72a2`, extracts only the exact reschedule AST method, and substitutes it into the installed Timeout with host globals and math. On Python 3.12.16/Linux, the host accepts NaN, replaces the deadline and cancels the original handle. With the pinned method, ValueError preserves the deadline and identical uncancelled handle; the original timeout fires on the next sleep(0) yield and becomes expired. No wall-clock delay, network request or full PR build is used. The harness's private handle checks are intentional implementation-level assertions. CPython/PSF retains upstream authorship and [license/notices](https://github.com/python/cpython/blob/da321791d9e69599d921cb03c415ffec5b69fb1c/LICENSE).

## Direct modifications versus auxiliary trigger writes

[Published comment](https://github.com/python/cpython/pull/163108#issuecomment-7403037269), **13:04:11 WIB**. PR created `2026-12-03T20:51:19Z`; checked within the one-month limit on 4 December around 13:06 WIB. Seven commits and a Dec 4 author/member discussion about API availability are visible; current head checks include53 successes and1 failure via API. Direct relevance to transactional-backend regression tests; no Trending/star-growth claim.

Pinned head: [61d12457d520e379af7f6584ae5ab85ac96f09f5](https://github.com/python/cpython/commit/61d12457d520e379af7f6584ae5ab85ac96f09f5). Inspected the getter, new tests, documentation and configure diff. Prior discussion addresses availability/big-memory checks, not the proposed trigger semantic control.

```bash
python3 docs/community/reproductions/cpython-163108-trigger-changes.py
```

Python 3.12.16/SQLite 3.53.1: update two source rows, each triggering one audit insertion; SELECT changes() is 2, total_changes delta 4 and audit row count 2. A zero-match UPDATE resets changes() to 0. This follows the primary [SQLite contract](https://www.sqlite.org/c3ref/changes.html), which excludes auxiliary trigger modifications. The SQL function on the installed SQLite is the evidence; the proposed Connection.changes getter, build-time feature detection, 64-bit boundary and full PR suite were not executed. The comment suggests a small additional contract test without repeating the availability discussion or claiming a new implementation bug.

Both publications were reloaded in the signed-in efanntyo browser and independently checked through the comment API for author, exact timestamp and permanent URL. Midday allocation 2/2; daily total 4/5 at this check. No generic quota reply or redundant implementation PR was opened.
