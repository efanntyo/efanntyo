"""Export only committed candidate files; optionally verify in an isolated directory."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'experiments/webhook-failure/'
README = '''# Webhook Failure Lab — standalone delivery candidate

Original Efanntyo TypeScript/Node lab using synthetic events under the MIT license.
This is a candidate export, not a published standalone repository, complete service or historical client project.

## Quickstart

Requires Node 24+ and npm. From this directory:

```sh
node demo-http.mjs
npm ci --ignore-scripts
npm run verify
```

The first command starts/stops its own loopback receiver and checks real requests, partial replay,
duplicate suppression and payload conflicts. No runtime package, API key or external service is required.
The install adds the pinned development compiler/types; the full verification includes typechecking,
all runtime tests and nine self-checking walkthroughs. Failure exits nonzero.

[HTTP protocol and limits](HTTP_RECEIVER.md), [SQLite receipts](SQLITE_REPLAY.md),
[bounded opt-in retry](RETRY.md), [read-only interruption evidence](INSPECTING_INTERRUPTION.md),
[reconciliation planning](RECONCILIATION_PLAN.md), [plan export](EXPORTING_RECONCILIATION_PLANS.md).

## Scope and provenance

Interrupted active events remain blocked. Plans/exports never release reservations or apply recovery.
Quiescence/fencing, transactional apply/atomic audit and durable scheduling are unfinished.
No public authentication/signature verification, exactly-once effect guarantee or production-readiness claim.
Known durations/operational data are not used; all webhook fixtures are synthetic.

EXPORT_MANIFEST.json pins the source repository commit and SHA-256 of every exported file except itself.
The package is private to prevent accidental npm publication. The generated CI runs the same verification.
The original incubator README is replaced here with this standalone quickstart; source, tests, lockfile,
other lab documentation and root MIT license are retained byte-for-byte.
Versions/licenses of the development dependencies remain documented in package-lock.json and the lab docs.
A matching manifest establishes byte consistency, not authenticated provenance or human approval.
'''
WORKFLOW = '''name: Tests
on: [push, pull_request]
permissions:
  contents: read
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '24'
          cache: npm
      - run: npm ci --ignore-scripts
      - run: npm run verify
'''


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, timeout=30).stdout


def snapshot(root, ref='HEAD'):
    # Resolve before every read; all blobs come from one immutable commit, never the worktree.
    commit = git(root, 'rev-parse', '--verify', '--end-of-options', ref + '^{commit}').decode().strip()
    if not re.fullmatch('[a-f0-9]{40}', commit):
        raise ValueError('a full SHA-1 Git commit is required')
    files = {}
    entries = git(root, 'ls-tree', '-r', '-z', commit, '--', PREFIX).split(b'\0')
    for entry in filter(None, entries):
        metadata, path = entry.split(b'\t', 1)
        mode, kind, oid = metadata.split()
        if mode != b'100644' or kind != b'blob':
            raise ValueError('candidate must contain only regular tracked files')
        source = path.decode('utf-8')
        relative = source.removeprefix(PREFIX)
        name = PurePosixPath(relative)
        if not source.startswith(PREFIX) or name.is_absolute() or '..' in name.parts or not relative:
            raise ValueError('invalid candidate path')
        if relative in ('LICENSE', 'EXPORT_MANIFEST.json', '.github/workflows/tests.yml'):
            raise ValueError('candidate collides with a generated export path')
        if relative != 'README.md':
            files[relative] = git(root, 'cat-file', 'blob', oid.decode())
    required = ('package.json', 'package-lock.json', 'tsconfig.json', 'demo-http.mjs', 'src/sqlite-replay.mts')
    if any(name not in files for name in required):
        raise ValueError('candidate source is incomplete')
    files['LICENSE'] = git(root, 'show', commit + ':LICENSE')
    files['README.md'] = README.encode()
    files['.github/workflows/tests.yml'] = WORKFLOW.encode()
    manifest = {'schema_version': 1, 'status': 'export_candidate_not_delivered',
                'source_repository': 'https://github.com/efanntyo/efanntyo', 'source_commit': commit,
                'source_prefix': PREFIX, 'readme_replaced_for_standalone_setup': True,
                'generator': 'scripts/export_webhook_candidate.py at the running checkout',
                'generator_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                'files': {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}}
    files['EXPORT_MANIFEST.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    return files, manifest


def export(root, destination, ref='HEAD'):
    files, manifest = snapshot(root, ref)
    destination = Path(destination)
    destination.mkdir()  # Exclusive creation; never replace an existing file/directory/symlink.
    try:
        for name, data in files.items():
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    except BaseException:
        shutil.rmtree(destination)
        raise
    return manifest


def verify_export(directory, manifest):
    directory = Path(directory)
    for name, expected in manifest['files'].items():
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != expected:
            raise ValueError('exported file differs from manifest: ' + name)
    # Validate local documentation targets as well as running real commands.
    for name in manifest['files']:
        if not name.endswith('.md'):
            continue
        path = directory / name
        for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
            target = target.split('#')[0].split(' ')[0]
            if target and '://' not in target and not (path.parent / target).exists():
                raise ValueError('missing documentation target: ' + target)
    for command in (['npm', 'ci', '--ignore-scripts'], ['npm', 'run', 'verify']):
        subprocess.run(command, cwd=directory, check=True, timeout=180)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref', default='HEAD', help='committed source ref (uncommitted files are ignored)')
    parser.add_argument('--output', type=Path, help='new directory; parent must exist')
    parser.add_argument('--verify', action='store_true', help='install locked dev dependencies and run full verification')
    args = parser.parse_args()
    if not args.output and not args.verify:
        parser.error('provide --output or --verify')
    try:
        if args.output:
            manifest = export(ROOT, args.output, args.ref)
            if args.verify:
                verify_export(args.output, manifest)
            removed = False
        else:
            with tempfile.TemporaryDirectory(prefix='webhook-export-') as directory:
                destination = Path(directory) / 'candidate'
                manifest = export(ROOT, destination, args.ref)
                verify_export(destination, manifest)
            removed = not Path(directory).exists()
        print(json.dumps({'checks_passed': True, 'source_commit': manifest['source_commit'],
                          'exported_files': len(manifest['files']) + 1, 'verified': args.verify,
                          'temporary_directory_removed': removed, 'delivered_repository': False}))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise SystemExit('Candidate export failed: ' + str(error)) from error


if __name__ == '__main__':
    main()
