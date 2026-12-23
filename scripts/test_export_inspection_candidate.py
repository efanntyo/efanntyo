import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from export_inspection_candidate import ROOT, PREFIX, git, snapshot, export, verify_export


class InspectionExportTests(unittest.TestCase):
    def commit(self, root):
        git(root, 'add', '.')
        git(root, '-c', 'user.name=Synthetic Test', '-c', 'user.email=synthetic@example.invalid',
            'commit', '-qm', 'synthetic fixture')
        return git(root, 'rev-parse', 'HEAD').decode().strip()

    def fixture(self, root):
        root.mkdir()
        git(root, 'init', '-q')
        for entry in filter(None, git(ROOT, 'ls-tree', '-r', '-z', 'HEAD', '--', PREFIX, 'LICENSE').split(b'\0')):
            meta, name = entry.split(b'\t', 1)
            target = root/name.decode()
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(git(ROOT, 'cat-file', 'blob', meta.split()[2].decode()))
        return self.commit(root)

    def test_pin_ignores_later_commits_dirty_and_untracked_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'repo'
            old = self.fixture(root)
            path = root/PREFIX/'inspect.cpp'
            before = path.read_bytes()
            path.write_text('later committed source'); self.commit(root)
            path.write_text('dirty source'); (root/PREFIX/'untracked.txt').write_text('untracked')
            files, manifest = snapshot(root, old)
            self.assertEqual(files['inspect.cpp'], before)
            self.assertEqual(path.read_text(), 'dirty source')
            self.assertNotIn('untracked.txt', files)
            self.assertEqual(manifest['source_commit'], old)
            self.assertEqual(files['LICENSE'], (root/'LICENSE').read_bytes())
            self.assertIn(b'-s . -v', files['PROFILE_README.md'])
            self.assertNotIn(PREFIX.encode(), files['PROFILE_README.md'])
            for name, data in files.items():
                if name != 'EXPORT_MANIFEST.json':
                    self.assertEqual(hashlib.sha256(data).hexdigest(), manifest['files'][name])

    def test_existing_file_directory_and_symlink_never_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'repo'; self.fixture(root)
            dest = Path(tmp)/'keep'; dest.mkdir(); (dest/'caller').write_text('retained')
            targets = [dest, dest/'caller']
            if sys.platform != 'win32':
                link = Path(tmp)/'link'; link.symlink_to(dest, target_is_directory=True); targets.append(link)
            for target in targets:
                with self.subTest(target=target), self.assertRaises(FileExistsError):
                    export(root, target)
            self.assertEqual((dest/'caller').read_text(), 'retained')

    def test_incomplete_bad_ref_collision_and_source_symlink_rejected_before_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'repo'; original = self.fixture(root); out = Path(tmp)/'out'
            with self.assertRaises(subprocess.SubprocessError):
                export(root, out, 'absent-synthetic-ref')
            self.assertFalse(out.exists())
            target = root/PREFIX/'evaluation-output.json'; data = target.read_bytes(); target.unlink(); self.commit(root)
            with self.assertRaisesRegex(ValueError, 'incomplete'):
                export(root, out)
            self.assertFalse(out.exists()); target.write_bytes(data)
            collision = root/PREFIX/'EXPORT_MANIFEST.json'; collision.write_text('caller'); self.commit(root)
            with self.assertRaisesRegex(ValueError, 'collision'):
                export(root, out)
            self.assertFalse(out.exists()); collision.unlink()
            if sys.platform != 'win32':
                target = root/PREFIX/'alias'; target.symlink_to('../../../outside'); self.commit(root)
                with self.assertRaisesRegex(ValueError, 'regular tracked'):
                    export(root, out)
                self.assertFalse(out.exists())

    def test_license_must_be_regular_and_committed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'repo'; self.fixture(root); out = Path(tmp)/'out'
            license = root/'LICENSE'; original = license.read_bytes(); license.unlink(); self.commit(root)
            with self.assertRaisesRegex(ValueError, 'incomplete'):
                export(root, out)
            self.assertFalse(out.exists())
            if sys.platform != 'win32':
                license.symlink_to('elsewhere'); self.commit(root)
                with self.assertRaisesRegex(ValueError, 'regular tracked'):
                    export(root, out)
                self.assertFalse(out.exists())

    def test_manifest_hash_doc_target_and_symlink_drift_fail_before_running_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'out'; manifest = export(ROOT, out)
            path = out/'EXPORT_MANIFEST.json'; original = path.read_bytes(); path.write_text('{}')
            with patch('export_inspection_candidate.subprocess.run') as runner:
                with self.assertRaisesRegex(ValueError, 'manifest differs'):
                    verify_export(out, manifest)
                runner.assert_not_called()
            path.write_bytes(original)
            source = out/'inspect.cpp'; before = source.read_bytes(); source.write_text('corrupt')
            with patch('export_inspection_candidate.subprocess.run') as runner:
                with self.assertRaisesRegex(ValueError, 'hash/type mismatch'):
                    verify_export(out, manifest)
                runner.assert_not_called()
            source.write_bytes(before)
            readme = out/'README.md'; before = readme.read_bytes(); readme.write_text('[missing](missing.md)')
            manifest['files']['README.md'] = hashlib.sha256(readme.read_bytes()).hexdigest()
            path.write_text(json.dumps(manifest, indent=2)+'\n')
            with patch('export_inspection_candidate.subprocess.run') as runner:
                with self.assertRaisesRegex(ValueError, 'documentation target'):
                    verify_export(out, manifest)
                runner.assert_not_called()
            readme.write_bytes(before)
            manifest['files']['README.md'] = hashlib.sha256(before).hexdigest()
            path.write_text(json.dumps(manifest, indent=2)+'\n')
            if sys.platform != 'win32':
                source.unlink(); source.symlink_to(out/'README.md')
                with patch('export_inspection_candidate.subprocess.run') as runner:
                    with self.assertRaisesRegex(ValueError, 'hash/type mismatch'):
                        verify_export(out, manifest)
                    runner.assert_not_called()

    def test_owned_partial_write_cleanup_does_not_touch_caller_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'out'; marker = Path(tmp)/'caller'; marker.write_text('retained')
            with patch('export_inspection_candidate.Path.write_bytes', side_effect=OSError('synthetic write failure')):
                with self.assertRaises(OSError):
                    export(ROOT, out)
            self.assertFalse(out.exists()); self.assertEqual(marker.read_text(), 'retained')

    def test_real_portable_cli_runs_standalone_suite_commands_and_refuses_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'candidate'
            cmd = [sys.executable, str(ROOT/'scripts/export_inspection_candidate.py'),
                   '--ref', git(ROOT, 'rev-parse', 'HEAD').decode().strip(), '--output', str(out), '--verify']
            run = subprocess.run(cmd, cwd=tmp, text=True, capture_output=True, timeout=180)
            self.assertEqual(run.returncode, 0, run.stderr)
            report = json.loads(run.stdout)
            self.assertTrue(report['verified']); self.assertFalse(report['delivered_repository'])
            files = snapshot(ROOT)[0]
            expected = (25, 28) if 'render_calibration.py' in files else ((22, 25) if 'calibration.py' in files else (18, 22))
            self.assertEqual(report['exported_files'], expected[0])
            self.assertIn(f'Ran {expected[1]} tests', run.stderr)
            original = (out/'EXPORT_MANIFEST.json').read_bytes()
            again = subprocess.run(cmd, cwd=tmp, text=True, capture_output=True, timeout=30)
            self.assertNotEqual(again.returncode, 0); self.assertEqual(again.stdout, '')
            self.assertEqual((out/'EXPORT_MANIFEST.json').read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
