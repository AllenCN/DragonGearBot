import socket
import pytest
import rolldice


@pytest.fixture(autouse=True)
def offline_and_restore_rng(monkeypatch):
    state = rolldice.random.getstate()
    original_connect = socket.socket.connect
    def guarded_connect(sock, address):
        # Windows asyncio implements socketpair using an internal loopback TCP
        # connection; permit that OS mechanism, but no external connections.
        if isinstance(address, tuple) and address[0] in ('127.0.0.1', '::1'):
            return original_connect(sock, address)
        raise AssertionError('Tests must not access external networks')
    def blocked(*args, **kwargs):
        raise AssertionError('Tests must not access the network')
    monkeypatch.setattr(socket.socket, 'connect', guarded_connect)
    monkeypatch.setattr(socket, 'create_connection', blocked)
    yield
    rolldice.random.setstate(state)
