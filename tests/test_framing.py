import socket
from pykv.framing import send_frame, recv_frame
from unittest.mock import Mock
from pykv.framing import recv_exact
import pytest

def test_framing():
    client, serveur = socket.socketpair()

    try:
        send_frame(client, b"HELLO")
        assert recv_frame(serveur) == b"HELLO"
    finally:
        client.close()
        serveur.close()

def test_lectures_partielles():
    sock = Mock()
    sock.recv.side_effect = [b"HE", b"LL", b"O"]

    assert recv_exact(sock, 5) == b"HELLO"

def test_deconnexion():
    sock = Mock()
    sock.recv.side_effect = [b"HE", b""]

    with pytest.raises(ConnectionError):
        recv_exact(sock, 5)