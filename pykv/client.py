import socket

from pykv.framing import send_frame, recv_frame
from pykv.protocol import (
    encoder_put,
    encoder_get,
    encoder_delete,
    decoder_reponse,
    STATUS_OK,
    STATUS_NOT_FOUND,
)


class PyKVClient:
    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port

    def _request(self, requete: bytes) -> bytes:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
            client.settimeout(10)
            client.connect((self.host, self.port))

            send_frame(client, requete)
            return recv_frame(client)

    def put(self, cle: str, valeur: str) -> None:
        requete = encoder_put(cle, valeur)
        reponse = self._request(requete)

        version, statut, contenu = decoder_reponse(reponse)

        if statut != STATUS_OK:
            raise RuntimeError("Échec de la commande PUT")

    def get(self, cle: str) -> str | None:
        requete = encoder_get(cle)
        reponse = self._request(requete)

        version, statut, contenu = decoder_reponse(reponse)

        if statut == STATUS_OK:
            return contenu

        elif statut == STATUS_NOT_FOUND:
            return None

        else:
            raise RuntimeError("Échec de GET")

    def delete(self, cle: str) -> bool:
        requete = encoder_delete(cle)
        reponse = self._request(requete)

        version, statut, contenu = decoder_reponse(reponse)

        if statut == STATUS_OK:
            return True

        elif statut == STATUS_NOT_FOUND:
            return False

        else:
            raise RuntimeError("Statut invalide")