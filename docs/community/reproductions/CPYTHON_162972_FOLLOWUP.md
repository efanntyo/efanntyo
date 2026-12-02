# argparse formatter follow-up — 2 December 2026

The [issue author replied](https://github.com/python/cpython/issues/162972#issuecomment-7333057590) that 3.13.18 works and 3.14.10 is affected on Linux. This is the author's runtime evidence, not a local 3.14 run. The morning [3.12 parsing baseline](cpython-162972-argparse.py) remains a separate probe.

Efanntyo's [published follow-up](https://github.com/python/cpython/issues/162972#issuecomment-7336568748) examines the 3.14.10 formatter method. In its positional regrouping loop, other collected group members must have option strings; the current positional is then appended. For two positional `nargs='?'` members this produces singleton groups, preserving individual brackets and omitting the group separator. A simple filter change would also need to account for later positional actions already consumed from `action_groups` and mixed optional/positional behavior tracked in gh-75949. No fix or bisected introducing commit is claimed.

## Source and reproduction

- Official tag: `v3.14.10`, resolved through annotated tag `9b739d95093ad87304a1db8a38745a0d2bbd8fb1` to commit `b703b2c5e704341d61e367b9b940b77ed11dded0`.
- [Pinned primary source](https://github.com/python/cpython/blob/b703b2c5e704341d61e367b9b940b77ed11dded0/Lib/argparse.py), Git blob `a106a718a995ba3174502a5d28bdc6a7a5e3e0da`.
- [Upstream license and notices](https://github.com/python/cpython/blob/b703b2c5e704341d61e367b9b940b77ed11dded0/LICENSE): Python Software Foundation License Version 2 and historical notices. The source credits Steven J. Bethard and Raymond Hettinger. Upstream source is read locally, not redistributed in this portfolio.
- The adjacent harness is original investigation code, created with AI assistance. It verifies the source blob, extracts only `HelpFormatter._get_actions_usage_parts` through AST and executes that method with host 3.12 parser actions. It supplies an empty-color theme and a long-option predicate as compatibility shims. The method itself is not modified.

Download the pinned file to a temporary directory (network required), then run from this repository root:

```bash
curl --fail --location https://raw.githubusercontent.com/python/cpython/b703b2c5e704341d61e367b9b940b77ed11dded0/Lib/argparse.py -o /tmp/cpython-31410-argparse.py
python3 docs/community/reproductions/cpython-162972-formatter314.py --source /tmp/cpython-31410-argparse.py
```

Verified on Python 3.12.16/Linux: `parts` is `["[-h]", "[a]", "[b]"]`, `positional_split` is 1 and `full_314_runtime` is false. This isolates a formatter-method boundary; it does not execute the full 3.14 interpreter, prove a complete parser regression or validate a patch. The source hash check guards against silently testing a changed file. No upstream code was added to the contribution fork.

Original issue created `2026-12-02T00:12:38Z`; full thread and author reply checked around 13:02 WIB. Current same-day author response and argparse project triage justify relevance and activity; no GitHub Trending or star-growth claim. Comment API and browser reload verify efanntyo publication at **13:02:24 WIB**, comment ID `7336568748`.
