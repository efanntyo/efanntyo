"""Export a pinned contract lab snapshot; never overwrite an existing destination."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True,
                          capture_output=True, timeout=30).stdout


ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'experiments/api-contract-change/'
README = '''# API Contract Change Lab — standalone candidate

Original Efanntyo Python standard-library lab under MIT, using synthetic data.
This is an export candidate, not a delivered repository or full OpenAPI compatibility engine.

## Quickstart

Python 3.11+, no packages, API keys or network services:

```sh
python demo.py
python demo_witnesses.py
python demo_scope.py
python -m unittest discover -s . -v
```

Each self-checking demo runs the real CLIs in a temporary directory; failure exits nonzero.
[Normalized format and policy](PROFILE_README.md), [presence-only witnesses](WITNESSES.md),
[acceptance boundary and lost-information control](SCOPE.md), [origin/context](SOURCES.md).

Direct checker: `python contract_diff.py fixtures/old.json fixtures/breaking.json` exits 2
with three modeled breaking findings. Use `fixtures/additive.json` as the new input for exit 0.
Invalid input exits 1 without report stdout; usage errors may also exit 2.
Zero findings is never a full compatibility or release-approval certificate.
Types, enums, status/auth, closed objects, references/composition and full OpenAPI are unsupported.
Do not silently drop constraints to force a real API into this format.

## Provenance and limits

EXPORT_MANIFEST.json identifies the immutable source commit, source and export hashes,
and this generator's hash. Code/tests/fixtures remain byte-identical; Markdown command paths
are adapted to the standalone root. Original profile README is retained as PROFILE_README.md
with the same command adaptation; this quickstart and CI are generated. Root MIT license retained.
Hashes prove byte consistency, not authenticated provenance, historical execution or approval.
All work is a new synthetic portfolio demonstration, not historical client delivery.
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
      - run: python -m unittest discover -s . -v
      - run: python demo.py > actual-demo.json && diff -u demo-output.json actual-demo.json
      - run: python demo_witnesses.py > actual-witness.json && diff -u witness-demo-output.json actual-witness.json
      - run: python demo_scope.py > actual-scope.json && diff -u scope-demo-output.json actual-scope.json
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(root, ref='HEAD'):
    commit = git(root, 'rev-parse', '--verify', '--end-of-options', ref+'^{commit}').decode().strip()
    if not re.fullmatch('[a-f0-9]{40}', commit):
        raise ValueError('full source commit required')
    files, source_hashes = {}, {}
    for entry in filter(None, git(root,'ls-tree','-r','-z',commit,'--',PREFIX).split(b'\0')):
        meta,path=entry.split(b'\t',1);mode,kind,oid=meta.split()
        name=path.decode().removeprefix(PREFIX)
        if mode!=b'100644' or kind!=b'blob' or '..' in PurePosixPath(name).parts:
            raise ValueError('only regular tracked candidate files accepted')
        if name in ('LICENSE','PROFILE_README.md','EXPORT_MANIFEST.json','.github/workflows/tests.yml'):
            raise ValueError('generated path collision')
        data=git(root,'cat-file','blob',oid.decode());source_hashes[name]=sha(data)
        if name.endswith('.md'):
            data=data.decode().replace(PREFIX,'').replace(' -s experiments/api-contract-change ', ' -s . ').encode()
        files['PROFILE_README.md' if name=='README.md' else name]=data
    required=('contract_diff.py','explain.py','demo.py','demo_witnesses.py','demo_scope.py',
              'test_contract_diff.py','test_witnesses.py','test_scope.py','fixtures/old.json',
              'SCOPE.md','PROFILE_README.md','WITNESSES.md','SOURCES.md')
    if any(name not in files for name in required):
        raise ValueError('incomplete candidate')
    files['LICENSE']=git(root,'show',commit+':LICENSE')
    files['README.md']=README.encode();files['.github/workflows/tests.yml']=WORKFLOW.encode()
    finite = {'finite_domain.py', 'finite-domain-output.json', 'test_finite_domain.py', 'FINITE_DOMAIN.md'}
    if finite.intersection(files) and not finite.issubset(files):
        raise ValueError('incomplete finite-domain evaluation')
    if finite.issubset(files):
        files['README.md'] = (README.replace('python demo_scope.py\n', 'python demo_scope.py\npython finite_domain.py\n').replace('Each self-checking demo runs the real CLIs in a temporary directory; failure exits nonzero.', 'The three earlier demos run real CLIs in temporary directories. The finite-domain command evaluates Python APIs and verifies saved evidence; all fail nonzero.')
            + '\n[Finite-domain evaluation](FINITE_DOMAIN.md): 4,225 synthetic contract pairs and presence-only witnesses; not general compatibility proof.\n').encode()
        files['.github/workflows/tests.yml'] = (WORKFLOW + '      - run: python finite_domain.py > actual-finite.json && diff -u finite-domain-output.json actual-finite.json\n').encode()
    manifest={'schema_version':1,'status':'export_candidate_not_delivered',
              'source_repository':'https://github.com/efanntyo/efanntyo','source_commit':commit,
              'source_prefix':PREFIX,'source_sha256':source_hashes,
              'generator_sha256':sha(Path(__file__).read_bytes()),
              'files':{name:sha(data) for name,data in sorted(files.items())}}
    files['EXPORT_MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    return files,manifest


def export(root, destination, ref='HEAD'):
    files,manifest=snapshot(root,ref);destination=Path(destination)
    destination.mkdir()
    try:
        for name,data in files.items():
            path=destination/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    except BaseException:
        shutil.rmtree(destination);raise
    return manifest


def verify_export(directory, manifest):
    directory=Path(directory)
    for name,expected in manifest['files'].items():
        if sha((directory/name).read_bytes())!=expected:
            raise ValueError('export hash mismatch: '+name)
        if name.endswith('.md'):
            for target in re.findall(r'\]\(([^)]+)\)',(directory/name).read_text()):
                target=target.split('#')[0]
                if target and '://' not in target and not (directory/name).parent.joinpath(target).exists():
                    raise ValueError('missing documentation target: '+target)
    subprocess.run([sys.executable,'-m','unittest','discover','-s','.', '-v'],cwd=directory,check=True,timeout=60,stdout=sys.stderr,stderr=sys.stderr)
    demos = [('demo.py','demo-output.json'),('demo_witnesses.py','witness-demo-output.json'),('demo_scope.py','scope-demo-output.json')]
    if 'finite_domain.py' in manifest['files']:
        demos.append(('finite_domain.py','finite-domain-output.json'))
    for demo,expected in demos:
        run=subprocess.run([sys.executable,demo],cwd=directory,check=True,capture_output=True,timeout=40)
        if run.stdout!=(directory/expected).read_bytes():
            raise ValueError('demo snapshot mismatch: '+demo)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref',default='HEAD');parser.add_argument('--output',type=Path)
    parser.add_argument('--verify',action='store_true');args=parser.parse_args()
    if not args.output and not args.verify:parser.error('provide --output or --verify')
    try:
        if args.output:
            manifest=export(ROOT,args.output,args.ref)
            if args.verify:verify_export(args.output,manifest)
        else:
            with tempfile.TemporaryDirectory(prefix='contract-export-') as tmp:
                out=Path(tmp)/'candidate';manifest=export(ROOT,out,args.ref);verify_export(out,manifest)
        print(json.dumps({'checks_passed':True,'source_commit':manifest['source_commit'],
                          'exported_files':len(manifest['files'])+1,'verified':args.verify,
                          'delivered_repository':False}))
    except (OSError,ValueError,subprocess.SubprocessError) as error:
        raise SystemExit('Contract export failed: '+str(error)) from error


if __name__=='__main__':main()
