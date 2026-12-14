import socket
import socketserver
import threading

from pykv.framing import send_frame, recv_frame
from pykv.storage import PyKV
from pykv.protocol import (
    decoder_requete,
    encoder_reponse_ok,
    encoder_reponse_not_found,
    encoder_reponse_erreur,
    OP_PUT,
    OP_GET,
    OP_DELETE,
)


def handle_client(
    client: socket.socket,
    db: PyKV,
    lock: threading.Lock
) -> None:

    try:
        msg = recv_frame(client)
        version, opcode, cle, valeur = decoder_requete(msg)

        if opcode == OP_PUT:
            with lock:
                db.put(cle, valeur)

            reponse = encoder_reponse_ok()

        elif opcode == OP_GET:
            with lock:
                resultat = db.get(cle)

            if resultat is None:
                reponse = encoder_reponse_not_found()
            else:
                reponse = encoder_reponse_ok(resultat)

        elif opcode == OP_DELETE:
            with lock:
                resultat = db.get(cle)

                if resultat is None:
                    reponse = encoder_reponse_not_found()
                else:
                    db.delete(cle)
                    reponse = encoder_reponse_ok()

        else:
            reponse = encoder_reponse_erreur("Opcode inconnu")

        send_frame(client, reponse)

    finally:
        client.close()


class PyKVServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    request_queue_size = 64


def create_server(
    host: str,
    port: int,
    db: PyKV
) -> PyKVServer:

    lock = threading.Lock()

    class RequestHandler(socketserver.BaseRequestHandler):
        def handle(self):
            self.request.settimeout(10)
            handle_client(self.request, db, lock)

    return PyKVServer((host, port), RequestHandler)


def start_server(host: str, port: int) -> None:
    db = PyKV("database.bin")

    try:
        with create_server(host, port, db) as serveur:
            print(f"PyKV server started on {host}:{port}")
            serveur.serve_forever()

    except KeyboardInterrupt:
        print("PyKV server stopped")

    finally:
        db.close()


if __name__ == "__main__":
    start_server("127.0.0.1", 9000)