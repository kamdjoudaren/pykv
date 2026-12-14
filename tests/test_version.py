import struct
from pykv.storage import PyKV
from pykv.record import (
    encoder_entete_fichier,
    decoder_entete_fichier
)


def test_encodage_entete():
    entete = encoder_entete_fichier()

    assert len(entete) == 5
    assert entete == b"PYKV\x02"


def test_decodage_entete():
    entete = encoder_entete_fichier()

    assert decoder_entete_fichier(entete) == 2

def test_ancien_format(tmp_path):
    chemin = tmp_path / "ancien.db"

    record = struct.pack("<BHI", 1, 3, 5)
    record += b"BTC" + b"95000"

    chemin.write_bytes(record)

    db = PyKV(chemin)

    assert db.version == 1
    assert db.get("BTC") == "95000"

    db.compact()

    assert db.version == 2
    assert db.get("BTC") == "95000"

    db.close()