import struct

import pytest
from pykv import protocol

from pykv.protocol import encoder_put, decoder_requete, encoder_get, VERSION, OP_GET, encoder_delete, OP_DELETE, encoder_reponse_ok, decoder_reponse, STATUS_OK, encoder_reponse_erreur, STATUS_ERROR


def test_encoder_decoder_put():
    message = encoder_put("BTC", "95000")

    resultat = decoder_requete(message)

    assert resultat == (1, 1, "BTC", "95000")


def test_version_invalide():
    message = bytearray(encoder_put("BTC", "95000"))

    message[0] = 7

    with pytest.raises(ValueError):
        decoder_requete(bytes(message))


def test_operation_invalide():
    message = bytearray(encoder_put("BTC", "95000"))

    message[1] = 99

    with pytest.raises(ValueError):
        decoder_requete(bytes(message))

def test_encoder_decoder_get():
    message = encoder_get("AAPL")

    resultat = decoder_requete(message)

    assert resultat == (VERSION, OP_GET, "AAPL", "")

def test_encoder_delete():
    message = encoder_delete("AAPL")
    resultat = decoder_requete(message)

    assert resultat == (VERSION, OP_DELETE, "AAPL", "")

def test_encoder_reponse_ok():
    message = encoder_reponse_ok("200")

    assert len(message) == 9
    assert message[:6] == struct.pack("!BBI",1,0,3)
    assert message[6:] == b"200"

def test_reponse_incomplete():
    message = encoder_reponse_ok("200")

    message_incomplet = message[:-1]

    with pytest.raises(ValueError, match="Longueur de réponse invalide"):
        decoder_reponse(message_incomplet)

def test_encoder_decoder_reponse_ok():
    message = encoder_reponse_ok("200")

    resultat = decoder_reponse(message)
    assert resultat == (VERSION, STATUS_OK, "200")

def test_version_reponse_invalide():
    message = bytearray(encoder_reponse_ok("200"))

    message[0] = 7

    with pytest.raises(ValueError, match="Version de réponse non supportée"):
        decoder_reponse(bytes(message))
def test_statut_reponse_invalide():
    message = bytearray(encoder_reponse_ok("200"))

    message[1] = 99

    with pytest.raises(ValueError, match="Statut de réponse inconnu"):
        decoder_reponse(bytes(message))

def test_entete_reponse_incomplet():
    message = encoder_reponse_ok("200")

    message_incomplet = message[:5]

    with pytest.raises(ValueError, match="En-tête de réponse invalide"):
        decoder_reponse(message_incomplet)

def test_reponse_not_found():
    message = protocol.encoder_reponse_not_found()

    assert len(message) == 6

    resultat = protocol.decoder_reponse(message)

    assert resultat == (
        protocol.VERSION,
        protocol.STATUS_NOT_FOUND,
        ""
    )

def test_encoder_reponse_erreur():
    message = encoder_reponse_erreur("Disque indisponible")

    resultat = decoder_reponse(message)

    assert resultat == (
        VERSION,
        STATUS_ERROR,
        "Disque indisponible"
    )