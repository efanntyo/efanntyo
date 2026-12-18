import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from export_contract_candidate import ROOT, PREFIX, git, snapshot, export, verify_export


class ContractExportTests(unittest.TestCase):
    def commit(self,root):
        git(root,'add','.')
        git(root,'-c','user.name=Synthetic Test','-c','user.email=synthetic@example.invalid','commit','-qm','synthetic fixture')
        return git(root,'rev-parse','HEAD').decode().strip()

    def fixture(self,root):
        root.mkdir();git(root,'init','-q')
        for entry in filter(None,git(ROOT,'ls-tree','-r','-z','HEAD','--',PREFIX,'LICENSE').split(b'\0')):
            meta,path=entry.split(b'\t',1);oid=meta.split()[2];dest=root/path.decode()
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(git(ROOT,'cat-file','blob',oid.decode()))
        return self.commit(root)

    def test_pinned_source_ignores_dirty_untracked_and_later_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'repo';old=self.fixture(root)
            source=root/PREFIX/'contract_diff.py';before=source.read_bytes()
            source.write_text('later committed synthetic bytes');self.commit(root)
            source.write_text('dirty synthetic bytes');(root/PREFIX/'untracked.txt').write_text('not exported')
            files,manifest=snapshot(root,old)
            self.assertEqual(files['contract_diff.py'],before)
            self.assertNotIn('untracked.txt',files)
            self.assertEqual(manifest['source_commit'],old)
            self.assertEqual(files['LICENSE'],(root/'LICENSE').read_bytes())
            self.assertNotIn(PREFIX,files['PROFILE_README.md'].decode())
            self.assertEqual(source.read_text(),'dirty synthetic bytes')
            for name,data in files.items():
                if name!='EXPORT_MANIFEST.json':self.assertEqual(hashlib.sha256(data).hexdigest(),manifest['files'][name])

    def test_existing_file_directory_and_symlink_are_not_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'repo';self.fixture(root)
            dest=Path(tmp)/'keep';dest.mkdir();(dest/'file').write_text('retained')
            targets=[dest,dest/'file']
            if sys.platform!='win32':
                link=Path(tmp)/'link';link.symlink_to(dest,target_is_directory=True);targets.append(link)
            for target in targets:
                with self.assertRaises(FileExistsError):export(root,target)
            self.assertEqual((dest/'file').read_text(),'retained')

    def test_tracked_symlink_or_reserved_collision_rejected_before_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'repo';self.fixture(root);out=Path(tmp)/'out'
            collision=root/PREFIX/'EXPORT_MANIFEST.json';collision.write_text('existing');self.commit(root)
            with self.assertRaisesRegex(ValueError,'collision'):export(root,out)
            self.assertFalse(out.exists());collision.unlink()
            if sys.platform!='win32':
                (root/PREFIX/'alias').symlink_to('../../../outside');self.commit(root)
                with self.assertRaisesRegex(ValueError,'regular tracked'):export(root,out)
                self.assertFalse(out.exists())

    def test_finite_evaluation_is_complete_or_absent_for_historical_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'repo';self.fixture(root)
            names=('finite_domain.py','finite-domain-output.json','test_finite_domain.py','FINITE_DOMAIN.md')
            files,_=snapshot(root)
            self.assertIn(b'python finite_domain.py',files['.github/workflows/tests.yml'])
            self.assertIn(b'FINITE_DOMAIN.md',files['README.md'])
            (root/PREFIX/'finite-domain-output.json').unlink();self.commit(root)
            out=Path(tmp)/'out'
            with self.assertRaisesRegex(ValueError,'incomplete finite-domain'):export(root,out)
            self.assertFalse(out.exists())
            for name in names:
                (root/PREFIX/name).unlink(missing_ok=True)
            readme=root/PREFIX/'README.md'
            readme.write_text(readme.read_text().split('## 18 December finite-domain evaluation')[0])
            self.commit(root);files,_=snapshot(root)
            self.assertNotIn(b'finite_domain.py',files['.github/workflows/tests.yml'])
            self.assertNotIn(b'FINITE_DOMAIN.md',files['README.md'])
            manifest=export(root,out);verify_export(out,manifest)

    def test_bad_ref_and_incomplete_source_do_not_create_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'repo';self.fixture(root);out=Path(tmp)/'out'
            with self.assertRaises(subprocess.SubprocessError):export(root,out,'absent-synthetic-ref')
            self.assertFalse(out.exists())
            (root/PREFIX/'explain.py').unlink();self.commit(root)
            with self.assertRaisesRegex(ValueError,'incomplete'):export(root,out)
            self.assertFalse(out.exists())

    def test_hash_or_doc_target_drift_rejected_before_test_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'out';manifest=export(ROOT,out)
            (out/'contract_diff.py').write_text('changed')
            with patch('export_contract_candidate.subprocess.run') as runner:
                with self.assertRaisesRegex(ValueError,'hash mismatch'):verify_export(out,manifest)
                runner.assert_not_called()
            manifest['files']['contract_diff.py']=hashlib.sha256((out/'contract_diff.py').read_bytes()).hexdigest()
            (out/'README.md').write_text('[missing](missing.md)')
            manifest['files']['README.md']=hashlib.sha256((out/'README.md').read_bytes()).hexdigest()
            with patch('export_contract_candidate.subprocess.run') as runner:
                with self.assertRaisesRegex(ValueError,'documentation target'):verify_export(out,manifest)
                runner.assert_not_called()

    def test_real_cli_portable_verification_and_reuse_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'out';cmd=[sys.executable,str(ROOT/'scripts/export_contract_candidate.py'),'--output',str(out),'--verify']
            run=subprocess.run(cmd,cwd=tmp,text=True,capture_output=True,timeout=60)
            self.assertEqual(run.returncode,0,run.stderr)
            report=json.loads(run.stdout);self.assertTrue(report['verified']);self.assertFalse(report['delivered_repository'])
            original=(out/'EXPORT_MANIFEST.json').read_bytes()
            again=subprocess.run(cmd,cwd=tmp,text=True,capture_output=True,timeout=60)
            self.assertNotEqual(again.returncode,0);self.assertEqual(again.stdout,'')
            self.assertEqual((out/'EXPORT_MANIFEST.json').read_bytes(),original)


if __name__=='__main__':unittest.main()
