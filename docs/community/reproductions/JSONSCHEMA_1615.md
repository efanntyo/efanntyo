# NaN identity lifetime probe — 6 December 2026

[Published comment](https://github.com/python-jsonschema/jsonschema/issues/1615#issuecomment-7452788049), 13:09:58 WIB. Original issue created 5 December 08:12:40 UTC; within one month. Read the complete issue/patch and all returned comments (none before posting), contribution instructions and repository policy paths. This fresh proposal is relevant to data-validation correctness and actual recent engineering activity; no popularity/Trending metric is inferred. No competing PR created under the repository's new-contributor PR restriction.

[Original probe](jsonschema-1615-generator.py) on CPython 3.12.16/Linux:

| Control | Current main helper | Proposed helper |
| --- | --- | --- |
| Retained list of 100 distinct NaNs | True | True |
| Same NaN object twice | False | False |
| Generator of 100 fresh NaNs | True; 100 values consumed | False; 3 values consumed; 2 IDs observed |

The minimal expression uniq(float('nan') for _ in range(100)) also returns True/False. In the proposal, the seen-key set retains IDs without owning the source NaNs. Once a consumed generator value is released, its ID can be reused; the old unsupported-values list retains the values. Suggested preserving ownership for identity keys or explicitly defining a concrete-container contract. Ordinary JSON arrays/lists retain their elements, so this does not establish a bug in that normal validation path. ID reuse is interpreter/allocation dependent.

Pins and complete-source SHA256 checks:
- python-jsonschema/jsonschema c17aa66023580f5cdf901a11009984427c62f4d9, _utils.py SHA256 2ead0d18d9ad3843aa34816f76ac2a4ddee386681c8a1d71006a022968e4759d.
- ETCaton/jsonschema 91d99d2634c3d0ea72b7a0caaeb4afb8729a382d, _utils.py SHA256 968ada4801175af4fb95967a962c286cf1f9cd367613c81fe9b64c81e1431a79.

Six unchanged helper definitions are extracted with AST into Mapping/Sequence/math globals and fresh sentinels; no full package build, installed-package result or complete upstream suite claim. Runtime-fetched source is not vendored; upstream COPYING is MIT, copyright Julian Berman. The wrapper/probe is original, not claimed as an upstream implementation. AI assistance disclosed. Browser account efanntyo, persisted comment and API author/ID/time independently verified.

Daily 1/5 so far; midday allocation 1/2. No duplicate/generic second message. CPython and pytest restrictions remain active; rank_bm25 PR #67 remains open/unmerged with no feedback returned. Original contribution fork unchanged.
