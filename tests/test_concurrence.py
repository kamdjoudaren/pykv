import threading
from concurrent.futures import ThreadPoolExecutor

from pykv.client import PyKVClient
from pykv.server import create_server
from pykv.storage import PyKV


def travail_client(i: int, port: int) -> None:
    client = PyKVClient("127.0.0.1", port)

    cle = f"cle_{i}"
    valeur = f"valeur_{i}"

    client.put(cle, valeur)

    assert client.get(cle) == valeur


def test_concurrence(tmp_path):
    db = PyKV(str(tmp_path / "database.bin"))

    try:
        with create_server("127.0.0.1", 0, db) as serveur:

            port = serveur.server_address[1]

            thread = threading.Thread(
                target=serveur.serve_forever,
                daemon=True
            )

            thread.start()

            try:
                with ThreadPoolExecutor(max_workers=20) as executor:
                    futures = []

                    for i in range(20):
                        future = executor.submit(
                            travail_client, i, port
                        )

                        futures.append(future)

                    for future in futures:
                        future.result()

                # Vérification finale des 20 écritures
                client = PyKVClient("127.0.0.1", port)

                for i in range(20):
                    assert client.get(f"cle_{i}") == f"valeur_{i}"

            finally:
                serveur.shutdown()
                thread.join()

    finally:
        db.close()