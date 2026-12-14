
import struct

# Version du protocole
VERSION = 1

# Codes des opérations
OP_PUT = 1
OP_GET = 2
OP_DELETE = 3

# En-tête :
# B = version (1 octet)
# B = opération (1 octet)
# H = longueur de clé (2 octets)
# I = longueur de valeur (4 octets)
# ! = big-endian
FORMAT_ENTETE = "!BBHI"

FORMAT_REPONSE = "!BBI"
STATUS_OK = 0
STATUS_NOT_FOUND = 1
STATUS_ERROR = 2


def encoder_put(cle: str, valeur: str) -> bytes:
    cle_bytes = cle.encode("utf-8")
    valeur_bytes = valeur.encode("utf-8")

    taille_cle = len(cle_bytes)
    taille_valeur = len(valeur_bytes)

    en_tete = struct.pack(
        FORMAT_ENTETE,
        VERSION,
        OP_PUT,
        taille_cle,
        taille_valeur
    )

    return en_tete + cle_bytes + valeur_bytes


def decoder_entete(en_tete: bytes):
    taille_entete = struct.calcsize(FORMAT_ENTETE)

    if len(en_tete) != taille_entete:
        raise ValueError("En-tête invalide")

    version, opcode, taille_cle, taille_valeur = struct.unpack(
        FORMAT_ENTETE,
        en_tete
    )

    return version, opcode, taille_cle, taille_valeur


def decoder_requete(message: bytes):
    # 1. Extraire l'en-tête
    taille_entete = struct.calcsize(FORMAT_ENTETE)
    en_tete = message[:taille_entete]

    # 2. Décoder l'en-tête
    version, opcode, taille_cle, taille_valeur = decoder_entete(en_tete)

    # 3. Vérifier la version du protocole
    if version != VERSION:
        raise ValueError("Version du protocole non supportée")

    # 4. Vérifier le code de l'opération
    operations_valides = {OP_PUT, OP_GET, OP_DELETE}

    if opcode not in operations_valides:
        raise ValueError("Opération inconnue")

    # 5. Calculer les positions
    debut_cle = taille_entete
    fin_cle = debut_cle + taille_cle

    debut_valeur = fin_cle
    fin_valeur = debut_valeur + taille_valeur

    # 6. Vérifier la longueur totale du message
    if len(message) != fin_valeur:
        raise ValueError("Longueur du message invalide")

    # 7. Extraire la clé et la valeur
    cle_bytes = message[debut_cle:fin_cle]
    valeur_bytes = message[debut_valeur:fin_valeur]

    # 8. Décoder les chaînes UTF-8
    cle = cle_bytes.decode("utf-8")
    valeur = valeur_bytes.decode("utf-8")

    # 9. Retourner les informations décodées
    return version, opcode, cle, valeur

def encoder_get(cle: str) -> bytes:
    cle_bytes = cle.encode("utf-8")

    taille_cle = len(cle_bytes)
    #construire l'en-tete
    en_tete = struct.pack(FORMAT_ENTETE, VERSION, OP_GET, taille_cle, 0)
    return en_tete + cle_bytes

def encoder_delete(cle: str) -> bytes:
    cle_bytes = cle.encode("utf-8")
    taille_cle = len(cle_bytes)
    #construire l'en tete
    en_tete = struct.pack(FORMAT_ENTETE, VERSION, OP_DELETE, taille_cle, 0)
    return en_tete + cle_bytes

def encoder_reponse_ok(valeur: str = "") -> bytes:
    valeur_bytes = valeur.encode("utf-8")
    taille_valeur = len(valeur_bytes)
    en_tete =struct.pack(FORMAT_REPONSE, VERSION, STATUS_OK, taille_valeur)
    return en_tete + valeur_bytes

def decoder_reponse(message: bytes):
    en_tete = message[:6]
    if len(en_tete) != 6:
        raise ValueError("En-tête de réponse invalide")
    version,statut,taille_valeur = struct.unpack(
        FORMAT_REPONSE,
        en_tete
    )
    if version != VERSION:
        raise ValueError("Version de réponse non supportée")
    debut_valeur = 6
    fin_valeur =debut_valeur + taille_valeur
    if len(message) != fin_valeur:
        raise ValueError("Longueur de réponse invalide")
    status_valides = {STATUS_OK, STATUS_NOT_FOUND, STATUS_ERROR}
    if statut not in status_valides:
        raise ValueError("Statut de réponse inconnu")
    valeur_bytes = message[debut_valeur:fin_valeur]
    valeur = valeur_bytes.decode("utf-8")
    return (version, statut, valeur)

def encoder_reponse_not_found():
    en_tete = struct.pack(FORMAT_REPONSE, VERSION, STATUS_NOT_FOUND, 0)
    return en_tete
def encoder_reponse_erreur(message: str)-> bytes:
    message_bytes = message.encode("utf-8")
    taille_message = len(message_bytes)
    en_tete = struct.pack(FORMAT_REPONSE,VERSION, STATUS_ERROR, taille_message )
    return en_tete + message_bytes

