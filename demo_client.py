from pykv.client import PyKVClient

client = PyKVClient("127.0.0.1", 9000)

assert client.get("persistance") == "PYKV"

print("Test de persistance réussi")