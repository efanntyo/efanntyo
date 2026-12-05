"""Bounded original probe: installed control vs one pinned PR method, deflate only.

No full PR build, other compression modes or memory benchmark is claimed.
"""
import ast
import hashlib
import io
import sys
import types
from urllib.request import urlopen
import zipfile

SHA = '0b5168a78dec285de09ac4a25e9601652e186c42'
URL = f'https://raw.githubusercontent.com/python/cpython/{SHA}/Lib/zipfile/__init__.py'
source = urlopen(URL, timeout=30).read()
assert hashlib.sha256(source).hexdigest() == '3182c2ba5aa657f698a0c3c458a4bece94116775e125d5d02616bc91ff7de9e4'
cls = next(n for n in ast.parse(source).body if isinstance(n, ast.ClassDef) and n.name == 'ZipExtFile')
method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == '_read1')
ns = dict(vars(zipfile))
exec(compile(ast.Module(body=[method], type_ignores=[]), URL, 'exec'), ns)
data = b'x' * 65536
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
    zf.writestr('synthetic', data)

class Recorder:
    def __init__(self, inner):
        self.inner = inner
        self.sizes = []
    def decompress(self, data, max_length):
        result = self.inner.decompress(data, max_length)
        self.sizes.append(len(result))
        return result
    def __getattr__(self, name):
        return getattr(self.inner, name)

print(sys.version.split()[0])
for mode in ('installed', 'pinned-method'):
    for correct_crc in (True, False):
        with zipfile.ZipFile(io.BytesIO(buf.getvalue())) as zf:
            info = zf.getinfo('synthetic')
            info.file_size = 5000
            info.CRC = zipfile.crc32(data[:5000]) if correct_crc else 0
            with zf.open(info) as stream:
                if mode == 'pinned-method':
                    stream._read1 = types.MethodType(ns['_read1'], stream)
                recorder = stream._decompressor = Recorder(stream._decompressor)
                assert stream.read(100) == data[:100]
                try:
                    remainder = stream.read()
                except zipfile.BadZipFile as error:
                    assert not correct_crc and 'CRC' in str(error)
                    outcome = 'BadZipFile CRC'
                else:
                    assert correct_crc and remainder == data[100:5000]
                    assert stream.read() == b''
                    outcome = '100+4900 bytes then EOF'
                if mode == 'pinned-method':
                    assert max(recorder.sizes) <= stream.MIN_READ_SIZE
                print(mode, correct_crc, outcome, recorder.sizes)
