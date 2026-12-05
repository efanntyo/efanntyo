"""Original mocked-BIO compatibility control, not a network TLS/PR build test."""
import ast
import asyncio
from asyncio import sslproto
import hashlib
import ssl
import sys
import types
from unittest import mock
from urllib.request import urlopen

SHA = 'e97a593bd2a009abe003781edf364a22889c3b0e'
URL = f'https://raw.githubusercontent.com/python/cpython/{SHA}/Lib/asyncio/sslproto.py'
source = urlopen(URL, timeout=30).read()
assert hashlib.sha256(source).hexdigest() == 'fd29fb73c1b3ce5df529791c32f3cc31165766217e34da82338748bee4fd7ca4'
cls = next(n for n in ast.parse(source).body if isinstance(n, ast.ClassDef) and n.name == 'SSLProtocol')
names = {'_is_transport_closing', '_do_flush', '_start_shutdown'}
methods = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in names]
assert len(methods) == 3
ns = dict(vars(sslproto))
exec(compile(ast.Module(body=methods, type_ignores=[]), URL, 'exec'), ns)

class App(asyncio.Protocol):
    def __init__(self):
        self.chunks = []
        self.eof_calls = 0
    def data_received(self, data):
        self.chunks.append(data)
    def eof_received(self):
        self.eof_calls += 1
        return False

print(sys.version.split()[0])
for mode in ('installed', 'pinned-methods'):
    loop = asyncio.new_event_loop()
    app = App()
    protocol = sslproto.SSLProtocol(loop, app, ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT), None)
    if mode == 'pinned-methods':
        for name in names:
            setattr(protocol, name, types.MethodType(ns[name], protocol))
    transport = mock.Mock()
    transport.is_closing.return_value = False
    protocol._transport = transport
    protocol._state = sslproto.SSLProtocolState.FLUSHING
    protocol._app_state = sslproto.AppProtocolState.STATE_CON_MADE
    protocol._eof_received = True
    protocol._app_reading_paused = True
    protocol._sslobj = mock.Mock()
    protocol._sslobj.read.side_effect = [b'buffered-before-fin', ssl.SSLWantReadError]
    app_transport = protocol._get_app_transport()
    try:
        assert app_transport.is_closing() is (mode == 'pinned-methods')
        app_transport.resume_reading()
        loop.run_until_complete(asyncio.sleep(0))
        loop.run_until_complete(asyncio.sleep(0))
        assert app.chunks == [b'buffered-before-fin']
        assert app.eof_calls == 1
        assert protocol._state is sslproto.SSLProtocolState.SHUTDOWN
        transport.close.assert_called_once_with()
        print(mode, 'buffered data delivered once; EOF once; close once')
    finally:
        if protocol._shutdown_timeout_handle:
            protocol._shutdown_timeout_handle.cancel()
        app_transport._closed = True
        loop.close()
