import pytest
import os

from pykv.storage import PyKV

def test_compaction(tmp_path):
    db = PyKV(tmp_path / "data.db")

    db.put("BTC", "100")
    db.put("BTC", "200")
    db.put("ETH", "500")
    db.delete("ETH")
    db.put("BTC", "300")

    db.compact()

    assert db.get("BTC") == "300"
    assert db.get("ETH") is None

    db.close()

def test_compaction_persistance(tmp_path):
    chemin = tmp_path / "data.db"
    db = PyKV(chemin)

    for i in range(100):
        db.put("BTC", str(i))

    taille_avant = chemin.stat().st_size

    db.compact()

    taille_apres = chemin.stat().st_size



    assert taille_apres < taille_avant

    db.close()

    db = PyKV(chemin)


    assert db.get("BTC") == "99"

    db.close()

def test_echec_compaction(tmp_path, monkeypatch):
    chemin = tmp_path / "data.db"
    db = PyKV(chemin)

    db.put("BTC", "95000")

    avant = chemin.read_bytes()

    def remplacement_impossible(*args):
        raise OSError("Échec simulé")

    monkeypatch.setattr(os, "replace", remplacement_impossible)

    with pytest.raises(OSError):
        db.compact()

    assert chemin.read_bytes() == avant
    assert db.get("BTC") == "95000"

    db.close()