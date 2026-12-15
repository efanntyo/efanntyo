# API Contract Change Lab export rehearsal

From a Git clone of this profile, Python 3.11+ and Git, no packages or network service:

```sh
python scripts/export_contract_candidate.py --ref bfd312b2a693aeb6fda2089564eb83781c063ea8 --verify
```

This immutable published commit contains the same candidate and license bytes as the 15 December morning profile head. The running generator is separately hashed. Use `--ref HEAD` (the default) to select the current committed candidate in a later checkout. Uncommitted/untracked candidate files are never read. A shallow clone might not contain the historical pin; fetch it or select an available verified commit explicitly. No network fetch is performed by the exporter.

The command creates a temporary standalone directory, checks its manifest hashes/local Markdown links, executes all 18 candidate methods and compares all three **complete** demo outputs, then removes the temporary directory. Test diagnostics go to stderr; stdout contains one JSON result with source_commit, exported_files, verified and delivered_repository. Actual local result on Python 3.12.16/Linux:

```json
{"checks_passed":true,"source_commit":"bfd312b2a693aeb6fda2089564eb83781c063ea8","exported_files":22,"verified":true,"delivered_repository":false}
```

Keep an inspectable export in a **new** directory whose parent already exists:

```sh
python scripts/export_contract_candidate.py --output /tmp/contract-candidate --verify
cd /tmp/contract-candidate
python demo.py
python demo_witnesses.py
python demo_scope.py
python -m unittest discover -s . -v
```

Existing directory/file/symlink destinations are refused, never replaced. Without --verify the output is an unverified export; the JSON says verified:false. Invalid refs, incomplete sources, tracked symlinks and generated-path collisions fail. The generator resolves the source commit once and reads Git blobs only. Source/test/fixture bytes and the root MIT license are retained. Markdown commands are adapted to the standalone root; original README content is retained as PROFILE_README.md with that adaptation. A new quickstart and Python 3.11–3.13 workflow are generated. That matrix is configuration, not evidence it has executed remotely.

EXPORT_MANIFEST.json records source commit, original candidate SHA-256 values, generated-file hashes and the running generator SHA-256. It excludes its own hash. These identify bytes and transformations; they do not authenticate provenance, historical execution, upstream acceptance or human approval. The verifier uses the generator-produced manifest and owned Markdown only, not unrelated files. It is not an untrusted-artifact security scanner.

Six exporter tests cover pinned-old-ref/dirty/untracked isolation, source/license/hash preservation, existing destination retention, tracked symlink/collision/incomplete/bad-ref rejection, corrupted hashes/missing documentation targets before execution, and real portable CLI verification/reuse failure.

This is original Efanntyo MIT work and synthetic data, not an adapted upstream codebase or historical client delivery. The lab retains its strict normalized required-field format and open-consumer assumptions; full OpenAPI/types/enums/auth/closed-object/runtime compatibility remain unsupported. Zero findings is not release approval. No repository was created; five delivered showcases remain. Before 19 December delivery inspect the final exact export, publish the standalone repository once, verify its own default-branch matrix and all demos, then update counts. Existing daily showcase maintenance and the 17 December review continue.
