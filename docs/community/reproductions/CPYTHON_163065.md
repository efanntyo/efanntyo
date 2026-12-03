# Preserve user-generator AttributeError identity — 3 December 2026

[Published comment](https://github.com/python/cpython/pull/163065#issuecomment-7377726890), verified as efanntyo at **19:09:50 WIB**. PR created `2026-12-03T09:02:09Z`; issue #163064 created `2026-12-03T08:59:13Z`. Both original dates are within one month. Full issue, PR description, diff, issue/inline comments and reviews were read; none contained this specific user-AttributeError sentinel test. Existing AttributeError mentions in both full test modules were inspected. At check time the same-day PR had one commit, awaiting-review status and 53 successful checks/one skipped check. Relevant to Python automation and exception/regression testing; no Trending/star-growth claim.

The PR catches AttributeError only while removing recreation attributes to detect a reused context manager. This suggests a complementary guard: AttributeError raised by the user's generator should keep its exact object identity rather than be rewritten as a reuse RuntimeError. The original [probe](cpython-163065-user-errors.py) verifies sync/async entry-before-yield and cleanup-after-yield sentinels.

## Pin and reproduce

Reviewed [official PR head 2b4d25d26f3b4f53f1e92903f3a96b47a8e350eb](https://github.com/python/cpython/commit/2b4d25d26f3b4f53f1e92903f3a96b47a8e350eb), including `Lib/contextlib.py` and sync/async test diffs. CPython/PSF retains upstream authorship and [license/notices](https://github.com/python/cpython/blob/2b4d25d26f3b4f53f1e92903f3a96b47a8e350eb/LICENSE). No upstream implementation is redistributed in this portfolio. AI assistance was disclosed publicly; CPython AI guidance was read earlier today.

```bash
curl --fail --location https://raw.githubusercontent.com/python/cpython/2b4d25d26f3b4f53f1e92903f3a96b47a8e350eb/Lib/contextlib.py -o /tmp/contextlib-pr163065.py
python3 docs/community/reproductions/cpython-163065-user-errors.py --source /tmp/contextlib-pr163065.py
```

The harness verifies Git blob `f1502e778be6eaab2a3437c93cccc60f383fb6c6`. On Python 3.12.16/Linux, all four sentinels preserve identity using installed contextlib. The same four pass after substituting only the exact pinned `__enter__`/`__aenter__` methods into the host classes. The original methods are restored in a finally block. Both phases print `same_error_identity: true`, `sync_async_cases: 4`, and `full_pr_module: false`.

The host cannot parse main's lazy-import syntax. The probe therefore selects the exact entry-method text from the hash-checked file and AST-parses only that text; it does not edit those method bodies or execute the full PR module. Host decorator creation and exit implementations remain in use. These are narrowly scoped compatibility controls, not a full main build, full test suite result or independently verified patch fix. The comment proposes regression coverage protecting the existing narrow catch, without claiming a newly discovered failing case in the PR. No duplicate implementation PR or contribution-fork modification was made.
