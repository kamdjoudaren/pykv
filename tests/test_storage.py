from pykv.storage import PyKV
import pytest


def test_put_get(tmp_path):
    chemin = tmp_path / "data.pykv"

    db = PyKV(chemin)

    db.put("AAPL", "190")

    assert db.get("AAPL") == "190"

    db.close()


def test_persistance_apres_reouverture(tmp_path):
    chemin = tmp_path / "data.pykv"

    db = PyKV(chemin)
    db.put("BTC", "95000")
    db.close()

    db2 = PyKV(chemin)

    try:
        assert db2.get("BTC") == "95000"
    finally:
        db2.close()

def test_delete(tmp_path):
        chemin = tmp_path / "data.pykv"
        db = PyKV(chemin)
        db.put("BTC", "95000")
        db.delete("BTC")
        assert db.get("BTC") is None

        db.close()
def test_mise_a_jour(tmp_path):
    chemin = tmp_path / "data.pykv"
    db = PyKV(chemin)
    db.put("AAPL", "180")
    db.put("AAPL", "200")
    assert db.get("AAPL") == "200"
    db.close()
def test_delete_apres_reouverture(tmp_path):
    chemin = tmp_path / "data.pykv"
    db = PyKV(chemin)
    db.put("AAPL", "180")
    db.delete("AAPL")
    db.close()
    db2 = PyKV(chemin)
    try:
        assert db2.get("AAPL") is None
    finally:
        db2.close()
def test_cle_inexistante(tmp_path):
    chemin = tmp_path / "data.pykv"
    db = PyKV(chemin)
    db.get("INCONNUE")
    assert db.get("INCONNUE") is None
    db.close()
def test_valeur_vide(tmp_path):
    chemin = tmp_path / "data.pykv"
    db = PyKV(chemin)
    db.put("BTC", "")
    assert db.get("BTC") ==""
    db.close()
def test_reinsertion_apres_suppression(tmp_path):
    chemin = tmp_path / "data.pykv"
    db = PyKV(chemin)
    db.put("BTC", "95000")
    db.delete("BTC")
    db.put("BTC", "97000")
    assert db.get("BTC") == "97000"
    db.close()

def test_entete_tronque(tmp_path):
    chemin = tmp_path / "data.pykv"

    chemin.write_bytes(b"\x01\x03")

    with pytest.raises(ValueError):
        db = PyKV(chemin)