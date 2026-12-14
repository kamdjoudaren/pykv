import socket
import struct


def send_frame(sock : socket.socket, message: bytes) -> None:
    longueur = len(message)
    longueur_encode = struct.pack("!I", longueur)
    resultat = longueur_encode + message
    sock.sendall(resultat)

def recv_exact(sock : socket.socket, n: int) -> bytes:
    donnees = b""
    while len(donnees) < n:
        chunk = sock.recv(n - len(donnees))
        if not chunk:
            raise ConnectionError("Connexion interrompue")
        donnees += chunk
    return donnees

def recv_frame(sock : socket.socket) -> bytes:
    header = recv_exact(sock, 4)
    longueur=struct.unpack("!I", header)[0]
    message = recv_exact(sock, longueur)
    return message
