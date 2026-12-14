import pytest

from pykv.storage import PyKV
from pykv.errors import CorruptionError


@pytest.mark.parametrize("octets_supprimes", [1, 4, 6, 15])
def test_troncature(tmp_path, octets_supprimes):
    chemin = tmp_path / "data.db"

    db = PyKV(chemin)
    db.put("BTC", "95000")
    db.close()

    donnees = chemin.read_bytes()

    chemin.write_bytes(donnees[:-octets_supprimes])

    with pytest.raises(CorruptionError):
        PyKV(chemin)

def test_octet_modifie(tmp_path):
    chemin = tmp_path / "data.db"

    db = PyKV(chemin)
    db.put("BTC", "95000")
    db.close()

    donnees = bytearray(chemin.read_bytes())

    position = 5 + 7 + 3

    donnees[position] ^= 1

    chemin.write_bytes(donnees)

    with pytest.raises(CorruptionError):
        PyKV(chemin)