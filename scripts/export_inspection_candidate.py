"""Export an immutable inspection snapshot into a new standalone directory."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'experiments/dimensional-inspection/'
REQUIRED = {'inspect.cpp', 'demo.py', 'demo-output.json', 'rectangle.pgm', 'test_inspection.py',
            'evaluate.py', 'evaluation-output.json', 'test_evaluation.py', 'EVALUATION.md',
            'render_demo.py', 'inspection_demo.svg', 'test_visual.py', 'README.md'}
RESERVED = {'LICENSE', 'PROFILE_README.md', 'EXPORT_MANIFEST.json', '.gitignore', '.github/workflows/tests.yml'}
README = '''# Synthetic Dimensional Inspection — standalone candidate

Original Efanntyo C++17/standard-library Python lab under MIT. Synthetic data only.
This is an isolated export rehearsal, not a published repository or factory metrology system.

![Six verified synthetic raster outcomes](inspection_demo.svg)

## Quickstart

Linux, C++17 `g++`, Python 3.11+. No packages, models, GPU, keys or network services:

```sh
python3 demo.py
python3 evaluate.py --check
python3 render_demo.py --check
python3 -m unittest discover -s . -v
```

Each command compiles/executes the actual local C++ source. The checks use temporary build/input
storage and reject changed saved evidence. [Sample output](demo-output.json),
[finite evaluation and complete trace](EVALUATION.md), [historical source quickstart](PROFILE_README.md).
Run `python3 evaluate.py --trace` to inspect every case/expected and observed result.

Direct CLI, after building:

```sh
g++ -std=c++17 -Wall -Wextra -Werror -pedantic -O2 inspect.cpp -o /tmp/inspect
/tmp/inspect rectangle.pgm 0.5 2 1.5 0
```

Only binary P2 rasters with one filled axis-aligned rectangle away from image borders are accepted.
Exit 0: both dimensions inside inclusive tolerance; 1: measured tolerance failure; 2: invalid or
unsupported input with no measurement JSON. Inclusive pixel-cell extents and supplied mm/pixel
are used; arbitrary rotations, camera/perspective/calibration uncertainty and subpixel edges
are unsupported. Exact synthetic zero error is not real-world accuracy evidence.

## Origin and delivery boundary

Code, tests, raster, saved summaries and SVG retain exact committed source bytes. Markdown
command paths are adapted to the standalone root. The original README is retained as
PROFILE_README.md; this README, CI and .gitignore are generated. Root MIT license is retained
byte-for-byte. EXPORT_MANIFEST.json records candidate/license commit, original source hashes,
export hashes and actual generator hash; these are consistency references, not authenticated
provenance or independent execution. Same-author finite evaluation, not historical client work.
Actual repository publication and successful CI at its own SHA remain separate requirements.
'''
WORKFLOW = '''name: Tests
on: [push, pull_request]
permissions:
  contents: read
jobs:
  verify:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python: ['3.11', '3.12', '3.13']
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python }}
      - run: g++ --version
      - run: python -m unittest discover -s . -v
      - run: python demo.py > /tmp/inspection-demo.json && diff -u demo-output.json /tmp/inspection-demo.json
      - run: python evaluate.py --check
      - run: python render_demo.py --check
'''


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, timeout=30).stdout


def sha(content):
    return hashlib.sha256(content).hexdigest()


def snapshot(root, ref='HEAD'):
    commit = git(root, 'rev-parse', '--verify', '--end-of-options', ref+'^{commit}').decode().strip()
    if not re.fullmatch('[a-f0-9]{40}', commit):
        raise ValueError('full source commit required')
    files, source_hashes = {}, {}
    names = set()
    for entry in filter(None, git(root, 'ls-tree', '-r', '-z', commit, '--', PREFIX, 'LICENSE').split(b'\0')):
        meta, raw = entry.split(b'\t', 1)
        mode, kind, oid = meta.split()
        path = raw.decode('utf-8')
        name = path.removeprefix(PREFIX)
        if mode != b'100644' or kind != b'blob' or '..' in PurePosixPath(name).parts:
            raise ValueError('only regular tracked candidate/license files accepted')
        if path != 'LICENSE' and name in RESERVED:
            raise ValueError('generated path collision: '+name)
        data = git(root, 'cat-file', 'blob', oid.decode())
        source_hashes[path] = sha(data)
        if path == 'LICENSE':
            files['LICENSE'] = data
            continue
        names.add(name)
        if name.endswith('.md'):
            data = data.decode('utf-8').replace(PREFIX, '').replace(
                '-s experiments/dimensional-inspection ', '-s . ').replace(
                'from the profile repository root', 'from the standalone repository root').encode('utf-8')
        files['PROFILE_README.md' if name == 'README.md' else name] = data
    if not REQUIRED <= names or 'LICENSE' not in files:
        raise ValueError('incomplete candidate/license snapshot')
    files['README.md'] = README.encode()
    files['.github/workflows/tests.yml'] = WORKFLOW.encode()
    files['.gitignore'] = b'__pycache__/\n*.py[cod]\nbuild/\n'
    manifest = dict(schema_version=1, status='export_candidate_not_delivered',
                    source_repository='https://github.com/efanntyo/efanntyo', source_commit=commit,
                    source_prefix=PREFIX, source_sha256=source_hashes,
                    generator_sha256=sha(Path(__file__).read_bytes()),
                    files={name:sha(data) for name, data in sorted(files.items())})
    files['EXPORT_MANIFEST.json'] = (json.dumps(manifest, indent=2)+'\n').encode()
    return files, manifest


def export(root, destination, ref='HEAD'):
    files, manifest = snapshot(root, ref)
    destination = Path(destination)
    destination.mkdir()  # Existing files, directories and symlinks are never reused.
    try:
        for name, data in files.items():
            path = destination/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    except BaseException:
        shutil.rmtree(destination)
        raise
    return manifest


def verify_export(directory, manifest):
    directory = Path(directory)
    saved_manifest = directory/'EXPORT_MANIFEST.json'
    if saved_manifest.is_symlink() or saved_manifest.read_bytes() != (json.dumps(manifest, indent=2)+'\n').encode():
        raise ValueError('export manifest differs')
    for name, expected in manifest['files'].items():
        path = directory/name
        if path.is_symlink() or not path.is_file() or sha(path.read_bytes()) != expected:
            raise ValueError('export hash/type mismatch: '+name)
        if name.endswith('.md'):
            for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                target = target.split('#')[0]
                if target and '://' not in target and not (path.parent/target).exists():
                    raise ValueError('missing documentation target: '+target)
    subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', '.', '-v'], cwd=directory,
                   check=True, timeout=180, stdout=sys.stderr, stderr=sys.stderr)
    run = subprocess.run([sys.executable, 'demo.py'], cwd=directory, check=True, capture_output=True, timeout=30)
    if run.stdout != (directory/'demo-output.json').read_bytes():
        raise ValueError('complete demo output mismatch')
    for command in ('evaluate.py', 'render_demo.py'):
        run = subprocess.run([sys.executable, command, '--check'], cwd=directory,
                             check=True, capture_output=True, timeout=60)
        if command == 'evaluate.py' and run.stdout != (directory/'evaluation-output.json').read_bytes():
            raise ValueError('complete evaluation output mismatch')
        if command == 'render_demo.py' and run.stdout != b'Verified 459 CLI cases and all six raster panels; saved SVG unchanged.\n':
            raise ValueError('complete visual check output mismatch')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref', default='HEAD')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if not args.output and not args.verify:
        parser.error('provide --output or --verify')
    try:
        if args.output:
            manifest = export(ROOT, args.output, args.ref)
            if args.verify:
                verify_export(args.output, manifest)
        else:
            with tempfile.TemporaryDirectory(prefix='inspection-export-') as tmp:
                out = Path(tmp)/'candidate'
                manifest = export(ROOT, out, args.ref)
                verify_export(out, manifest)
        print(json.dumps(dict(checks_passed=True, source_commit=manifest['source_commit'],
                              exported_files=len(manifest['files'])+1, verified=args.verify,
                              delivered_repository=False)))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise SystemExit('Inspection export failed: '+str(error)) from error


if __name__ == '__main__':
    main()
