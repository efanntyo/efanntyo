import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from export_webhook_candidate import ROOT, PREFIX, export, snapshot, verify_export


class ExportTests(unittest.TestCase):
    def fixture(self, root):
        subprocess.run(['git', 'init', '-q', str(root)], check=True)
        lab = root / PREFIX
        lab.mkdir(parents=True)
        for name in ('package.json', 'package-lock.json', 'tsconfig.json', 'demo-http.mjs', 'src/sqlite-replay.mts'):
            p = lab / name; p.parent.mkdir(exist_ok=True); p.write_bytes(b'synthetic committed bytes\n')
        (root / 'LICENSE').write_text('synthetic MIT notice')
        (root / 'DO_NOT_EXPORT.txt').write_text('synthetic outside-scope record')
        self.commit(root)
        return lab

    def commit(self, root):
        subprocess.run(['git', '-C', str(root), 'add', '.'], check=True)
        subprocess.run(['git', '-C', str(root), '-c', 'user.name=Synthetic Test', '-c', 'user.email=synthetic@example.invalid',
                        'commit', '-qm', 'synthetic export fixture'], check=True)

    def test_pinned_snapshot_ignores_uncommitted_and_unrelated_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); lab = self.fixture(root)
            (lab / 'package.json').write_text('uncommitted synthetic changes')
            (lab / 'untracked.txt').write_text('synthetic untracked input')
            files, manifest = snapshot(root)
            self.assertEqual(files['package.json'], b'synthetic committed bytes\n')
            self.assertNotIn('DO_NOT_EXPORT.txt', files); self.assertNotIn('untracked.txt', files)
            self.assertEqual(files['LICENSE'], b'synthetic MIT notice')
            self.assertEqual(manifest['status'], 'export_candidate_not_delivered')
            self.assertIn('quiescence', files['README.md'].decode().lower())
            self.assertNotIn('working-directory:', files['.github/workflows/tests.yml'].decode())
            for name, expected in manifest['files'].items():
                self.assertEqual(hashlib.sha256(files[name]).hexdigest(), expected)
            self.assertEqual((lab / 'package.json').read_text(), 'uncommitted synthetic changes')

    def test_existing_destinations_are_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'repo'; root.mkdir(); self.fixture(root)
            output = Path(directory) / 'output'; output.mkdir(); (output / 'keep').write_text('synthetic retained')
            for target in (output, output / 'keep'):
                with self.assertRaises(FileExistsError): export(root, target)
            self.assertEqual((output / 'keep').read_text(), 'synthetic retained')
            self.assertEqual(list(output.iterdir()), [output / 'keep'])

    @unittest.skipIf(sys.platform == 'win32', 'POSIX symlink fixture')
    def test_tracked_symlinks_are_rejected_before_creating_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'repo'; root.mkdir(); lab = self.fixture(root)
            (lab / 'alias').symlink_to('../../../outside-synthetic')
            self.commit(root)
            output = Path(directory) / 'output'
            with self.assertRaisesRegex(ValueError, 'regular tracked files'): export(root, output)
            self.assertFalse(output.exists())

    def test_reserved_export_path_collision_fails_without_creating_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'repo'; root.mkdir(); lab = self.fixture(root)
            (lab / 'EXPORT_MANIFEST.json').write_text('synthetic preexisting source manifest')
            self.commit(root)
            output = Path(directory) / 'output'
            with self.assertRaisesRegex(ValueError, 'generated export path'): export(root, output)
            self.assertFalse(output.exists())

    def test_changed_file_or_missing_document_target_fails_before_npm(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'repo'; root.mkdir(); self.fixture(root)
            output = Path(directory) / 'output'; manifest = export(root, output)
            (output / 'package.json').write_text('corrupted synthetic output')
            with self.assertRaisesRegex(ValueError, 'differs from manifest'): verify_export(output, manifest)
            manifest['files']['package.json'] = hashlib.sha256((output / 'package.json').read_bytes()).hexdigest()
            (output / 'README.md').write_text('[missing](absent-synthetic.md)')
            manifest['files']['README.md'] = hashlib.sha256((output / 'README.md').read_bytes()).hexdigest()
            with self.assertRaisesRegex(ValueError, 'missing documentation target'): verify_export(output, manifest)

    def test_installed_dependency_documentation_is_not_treated_as_owned_source(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'export'
            manifest = export(ROOT, output)
            dependency = output / 'node_modules' / 'synthetic-dependency'
            dependency.mkdir(parents=True)
            (dependency / 'README.md').write_text('[mail](mailto:synthetic@example.invalid) [foreign](not-a-project-file.md)')
            with patch('export_webhook_candidate.subprocess.run') as run:
                verify_export(output, manifest)
            self.assertEqual(run.call_count, 2)

    def test_real_cli_is_portable_refuses_reuse_and_invalid_ref_without_false_success(self):
        script = ROOT / 'scripts/export_webhook_candidate.py'
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'export'
            command = [sys.executable, str(script), '--output', str(output)]
            result = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertFalse(report['verified']); self.assertFalse(report['delivered_repository'])
            self.assertEqual(report['exported_files'], len(list(p for p in output.rglob('*') if p.is_file())))
            before = (output / 'EXPORT_MANIFEST.json').read_bytes()
            result = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(result.returncode, 0); self.assertEqual(result.stdout, '')
            self.assertEqual((output / 'EXPORT_MANIFEST.json').read_bytes(), before)
            missing = Path(directory) / 'absent'
            result = subprocess.run([sys.executable, str(script), '--ref', 'synthetic-ref-not-found', '--output', str(missing)],
                                    cwd=directory, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(result.returncode, 0); self.assertEqual(result.stdout, ''); self.assertFalse(missing.exists())
