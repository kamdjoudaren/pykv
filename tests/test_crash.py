import subprocess
import sys
import time
import pytest

from pykv.record import encoder_enregistrement
from pykv.errors import CorruptionError

from pykv.storage import PyKV


def test_crash(tmp_path):
    chemin = tmp_path / "data.db"
    signal = tmp_path / "ready"

    code = """
import sys
import time
from pathlib import Path
from pykv.storage import PyKV

db = PyKV(sys.argv[1])

for i in range(100):
    db.put(str(i), str(i * 10))

Path(sys.argv[2]).touch()

time.sleep(60)
"""

    processus = subprocess.Popen([
        sys.executable,
        "-c",
        code,
        str(chemin),
        str(signal)
    ])

    try:
        limite = time.monotonic() + 10

        while not signal.exists():
            if processus.poll() is not None:
                raise RuntimeError("Le processus enfant a échoué")

            if time.monotonic() > limite:
                raise TimeoutError("Écriture trop longue")

            time.sleep(0.01)

    finally:
        if processus.poll() is None:
            processus.kill()

        processus.wait()

    db = PyKV(chemin)

    try:
        for i in range(100):
            assert db.get(str(i)) == str(i * 10)
    finally:
        db.close()

def test_crash_record_incomplet(tmp_path):
    chemin = tmp_path / "data.db"

    db = PyKV(chemin)
    db.put("BTC", "95000")
    db.close()

    record = encoder_enregistrement("ETH", "3500")

    with open(chemin, "ab") as fichier:
        fichier.write(record[:-2])

    with pytest.raises(CorruptionError):
        PyKV(chemin)