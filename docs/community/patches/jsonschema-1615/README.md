# Applicable NaN-subclass patch for jsonschema #1615

Prepared 8 December 2026 in response to [the author's request for a concrete, concise update](https://github.com/python-jsonschema/jsonschema/issues/1615#issuecomment-7508243133). This is a patch artifact, not an upstream PR, acceptance claim or new portfolio application.

## Base and attribution

Apply [exact-float-nan.patch](exact-float-nan.patch) on **ege-arhan/jsonschema `e4e7fdbff2a2edd3ae718a0b47ab0a5f0c260c25`** ([source](https://github.com/ege-arhan/jsonschema/commit/e4e7fdbff2a2edd3ae718a0b47ab0a5f0c260c25)). Ege Arhan's retained-value NaN-key implementation fixes the earlier iterator-lifetime issue and remains intact for built-in floats. Efanntyo's incremental change restricts that optimization to exact built-in `float`, preserving the pre-existing fallback for subclasses that can override equality/hashing. Two new unittest methods cover unhashable/hashable subclasses, shared versus distinct objects, nested sequences/mappings and generators.

The copied context is limited to `jsonschema/_utils.py` and `jsonschema/tests/test_utils.py`; the complete source files are not bundled. The patch contains upstream context under the [complete retained MIT notice](UPSTREAM_LICENSE.txt), copyright Julian Berman. No full upstream implementation is claimed as original. This is AI-assisted contribution work, not a historical client deliverable. The proposed fallback intentionally retains its existing slower path for custom subclasses; no performance improvement or full type-system equivalence is claimed.

## Apply and test

Use an isolated source checkout with the upstream runtime dependencies installed. Download the patch using GitHub's **Raw** button. With `PATCH` referring to that downloaded file:

```sh
git clone https://github.com/ege-arhan/jsonschema.git jsonschema-review
cd jsonschema-review
git checkout --detach e4e7fdbff2a2edd3ae718a0b47ab0a5f0c260c25
git apply --check /absolute/path/to/exact-float-nan.patch
git apply /absolute/path/to/exact-float-nan.patch
python -m unittest jsonschema.tests.test_utils jsonschema.tests.test_types -q
```

If dependencies are absent, follow the pinned upstream project's installation instructions first. The reported execution used existing runtime dependencies and source imports, not a new packaging/build installation.

Verified locally on **CPython 3.12.16/Linux**:

- Adding the two new tests to the unmodified base: **41 utility tests, 2 errors**, both unhashable-NaN cases.
- With the patch: **41 utility + 15 type tests = 56 passed**.
- Applied with `git apply --check` and `git apply` to a second clean checkout at the exact base; the same **56 tests passed** there.
- `git diff --check` passed. Full-package suite, lint, static typing and alternate interpreters were **not run**.

The source-tree tests import the local patched `jsonschema/_utils.py`, not a different installed copy. This addresses the reported subclass boundary while retaining the existing built-in-NaN generator/identity tests. The upstream authors decide whether to incorporate it; no competing PR or new contribution fork was created.
