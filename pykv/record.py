from .errors import CorruptionError
import struct
import zlib
MAGIC = b"PYKV"
VERSION = 2

def encoder_texte(texte: str) -> bytes:
    return texte.encode('utf-8')

def encoder_entete(operation: int, longueur_cle: int, longueur_valeur: int) -> bytes:

    return struct.pack("<BHI", operation, longueur_cle, longueur_valeur)
def decoder_entete(entete: bytes):
    return struct.unpack("<BHI", entete)
def encoder_enregistrement(cle: str, valeur: str) -> bytes:
    cle_utf8 = encoder_texte(cle)

    valeur_utf8 = encoder_texte(valeur)

    entete = encoder_entete(1, len(cle_utf8), len(valeur_utf8))
    record = entete + cle_utf8 + valeur_utf8
    checksum = zlib.crc32(record)
    checksum_bytes = struct.pack("<I", checksum)
    return record + checksum_bytes


    return entete + cle_utf8 + valeur_utf8
def encoder_suppression(cle: str) -> bytes:
    cle_utf8 = encoder_texte(cle)
    entete = encoder_entete(2,len(cle_utf8), 0)
    record = entete + cle_utf8
    checksum = zlib.crc32(record)
    checksum_bytes = struct.pack("<I", checksum)
    return record+ checksum_bytes

enregistrement = encoder_enregistrement("BTC", "95000")


print(enregistrement.hex(" "))
print(len(enregistrement))

def verifier_checksum(record: bytes, checksum_bytes: bytes) -> int:
    if len(checksum_bytes)!=4:
        raise CorruptionError("Checksum tronqué ou taille incorrecte")
    checksum = struct.unpack("<I", checksum_bytes)[0]
    checksum_cr = zlib.crc32(record)
    if checksum != checksum_cr:
        raise CorruptionError("Coruption détectée.")

def encoder_entete_fichier() -> bytes:
    version_bytes= struct.pack("<B", VERSION)
    return MAGIC + version_bytes
def decoder_entete_fichier(entete: bytes) -> int:
    if len(entete)!=5:
        raise CorruptionError("La taille de lerreur doit etre de 5")
    entete_4 = entete[:4]
    if entete_4 != MAGIC:
        raise CorruptionError("Les 4 premiers octets de enteteet MAGIC doivent etre égaux")
    entete_4_decode = struct.unpack("<B", entete[4:])[0]
    if entete_4_decode != VERSION:
        raise ValueError("Erreur")
    return entete_4_decode


