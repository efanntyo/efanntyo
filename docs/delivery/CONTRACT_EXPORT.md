# API Contract Change Lab export rehearsal

From a Git clone of this profile, Python 3.11+ and Git, no packages or network service:

```sh
python scripts/export_contract_candidate.py --ref HEAD --verify
```

Use the exact post-fix committed source selected for delivery; HEAD selects the current committed candidate. Uncommitted/untracked files are never read. The running generator is separately hashed and no network fetch is performed. Inspect EXPORT_MANIFEST.json for the resolved source commit before publication.

As of the 17 December repair the candidate has 20 methods and produces 23 exported files. The command verifies manifest/local Markdown links, executes all methods and compares all three complete demo outputs before removing its temporary directory. The original bfd312b pin and its 18-test/22-file result are historical 15 December evidence and **predate the strict report-type fix**; do not use that pin as the final delivery candidate.

The 17 December local rehearsal used a temporary local Git snapshot built from remote-verified source plus the current fix, not a fresh clone of the newer remote commit. It passed 20 methods/three demos with 23 files. CI runs the exporter again at the actual published checkout. Hashes identify content; successful local export does not establish standalone publication or its own Python matrix.

Keep an inspectable export in a **new** directory whose parent already exists:

```sh
python scripts/export_contract_candidate.py --output /tmp/contract-candidate --verify
cd /tmp/contract-candidate
python demo.py
python demo_witnesses.py
python demo_scope.py
python finite_domain.py
python -m unittest discover -s . -v
```

Existing directory/file/symlink destinations are refused, never replaced. Without --verify the output is an unverified export; the JSON says verified:false. Invalid refs, incomplete sources, tracked symlinks and generated-path collisions fail. The generator resolves the source commit once and reads Git blobs only. Source/test/fixture bytes and the root MIT license are retained. Markdown commands are adapted to the standalone root; original README content is retained as PROFILE_README.md with that adaptation. A new quickstart and Python 3.11–3.13 workflow are generated. That matrix is configuration, not evidence it has executed remotely.

EXPORT_MANIFEST.json records source commit, original candidate SHA-256 values, generated-file hashes and the running generator SHA-256. It excludes its own hash. These identify bytes and transformations; they do not authenticate provenance, historical execution, upstream acceptance or human approval. The verifier uses the generator-produced manifest and owned Markdown only, not unrelated files. It is not an untrusted-artifact security scanner.

Six exporter tests cover pinned-old-ref/dirty/untracked isolation, source/license/hash preservation, existing destination retention, tracked symlink/collision/incomplete/bad-ref rejection, corrupted hashes/missing documentation targets before execution, and real portable CLI verification/reuse failure.

This is original Efanntyo MIT work and synthetic data, not an adapted upstream codebase or historical client delivery. The lab retains its strict normalized required-field format and open-consumer assumptions; full OpenAPI/types/enums/auth/closed-object/runtime compatibility remain unsupported. Zero findings is not release approval. No repository was created; five delivered showcases remain. Before 19 December delivery inspect the final exact export, publish the standalone repository once, verify its own default-branch matrix and all demos, then update counts. Existing daily showcase maintenance and the 17 December review continue.

## 18 December evaluation extension

Current-source exports include the [finite-domain evaluator](../../experiments/api-contract-change/FINITE_DOMAIN.md), saved evidence, tests and protocol: **27 files, 23 candidate methods and four self-checking commands**. The generator adds its quickstart/CI invocation only when the complete four-file evaluation is present; incomplete evaluation sources fail before an output directory is created. Historical refs with none of those files retain the earlier three-command export. This distinction preserves the earlier 23-file/20-method evidence rather than rewriting it as a current result.

Seven exporter test methods now cover the original isolation/preservation controls plus complete/partial/historical evaluation sources. The local rehearsal uses a temporary Git snapshot of the remote-verified baseline plus this increment; remote CI must still verify the published commit. A generated Python 3.11–3.13 workflow remains configuration until the standalone repository's matrix actually runs. Repository/showcase counts and the 19 December delivery target are unchanged.
