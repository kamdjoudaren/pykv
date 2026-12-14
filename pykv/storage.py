import os
import tempfile

from .errors import CorruptionError

from .record import (
    encoder_enregistrement,
    decoder_entete,
    encoder_suppression,
    verifier_checksum,
    encoder_entete_fichier,
    MAGIC,
    decoder_entete_fichier,
    VERSION
)


class PyKV:

    def __init__(self, chemin):
        self.chemin = chemin
        self.index = {}
        self.fichier = open(chemin, "a+b")

        try:
            self._initialiser_format()
            self._reconstruire_index()
        except Exception:
            self.fichier.close()
            raise

    def close(self):
        self.fichier.close()

    def put(self, cle: str, valeur: str) -> None:
        if self.version == 1:
            raise ValueError("Ancien format : migration nécessaire")

        if len(valeur.encode("utf-8")) > 1_048_576:
            raise ValueError("Valeur trop grande")

        enregistrement = encoder_enregistrement(cle, valeur)

        self.fichier.seek(0, 2)
        position = self.fichier.tell()

        self.fichier.write(enregistrement)
        self.fichier.flush()

        self.index[cle] = position

    def get(self, cle: str) -> str | None:
        if cle not in self.index:
            return None

        position = self.index[cle]
        self.fichier.seek(position)

        entete = self.fichier.read(7)

        if len(entete) != 7:
            raise CorruptionError("En-tête tronqué")

        operation, longueur_cle, longueur_valeur = decoder_entete(entete)

        if longueur_valeur > 1_048_576:
            raise CorruptionError("Valeur trop grande")

        cle_lue = self.fichier.read(longueur_cle)

        if len(cle_lue) != longueur_cle:
            raise CorruptionError("Clé tronquée")

        valeur_lue = self.fichier.read(longueur_valeur)

        if len(valeur_lue) != longueur_valeur:
            raise CorruptionError("Valeur tronquée")

        if self.version == 2:
            checksum_bytes = self.fichier.read(4)
            record = entete + cle_lue + valeur_lue
            verifier_checksum(record, checksum_bytes)

        if operation != 1 or cle_lue != cle.encode("utf-8"):
            raise CorruptionError("Index incohérent")

        try:
            return valeur_lue.decode("utf-8")
        except UnicodeDecodeError as erreur:
            raise CorruptionError("Valeur UTF-8 invalide") from erreur

    def _reconstruire_index(self):
        print("Version actuelle : ", self.version)

        if self.version == 2:
            self.fichier.seek(5)
        else:
            self.fichier.seek(0)

        while True:
            position = self.fichier.tell()
            entete = self.fichier.read(7)

            if entete == b"":
                break

            if len(entete) != 7:
                raise CorruptionError("En-tête tronqué")

            operation, longueur_cle, longueur_valeur = decoder_entete(entete)
            print("Position :", position)
            print("En-tête brut :", entete.hex(" "))
            print("Opération :", operation)
            print("Longueur clé :", longueur_cle)
            print("Longueur valeur :", longueur_valeur)

            if longueur_valeur > 1_048_576:
                raise CorruptionError("Valeur trop grande")

            cle_bytes = self.fichier.read(longueur_cle)
            valeur_bytes = self.fichier.read(longueur_valeur)

            if len(cle_bytes) != longueur_cle:
                raise CorruptionError("Clé tronquée")

            if len(valeur_bytes) != longueur_valeur:
                raise CorruptionError("Valeur tronquée")

            if self.version == 2:
                checksum_bytes = self.fichier.read(4)
                record = entete + cle_bytes + valeur_bytes
                verifier_checksum(record, checksum_bytes)

            try:
                cle = cle_bytes.decode("utf-8")
                valeur_bytes.decode("utf-8")
            except UnicodeDecodeError as erreur:
                raise CorruptionError("Record UTF-8 invalide") from erreur

            if operation == 1:
                self.index[cle] = position

            elif operation == 2:
                if longueur_valeur != 0:
                    raise CorruptionError("Tombstone invalide")

                self.index.pop(cle, None)

            else:
                raise CorruptionError("Opération inconnue")

    def delete(self, cle: str):

        if self.version == 1:
            raise ValueError("Ancien format : migration nécessaire")

        if cle not in self.index:
            return None

        tombstone = encoder_suppression(cle)

        self.fichier.seek(0, 2)
        self.fichier.write(tombstone)
        self.fichier.flush()

        del self.index[cle]

    def _initialiser_format(self):

        self.fichier.seek(0, 2)
        taille = self.fichier.tell()

        # Nouveau fichier vide
        if taille == 0:
            self.fichier.write(encoder_entete_fichier())
            self.fichier.flush()
            self.version = VERSION
            return

        self.fichier.seek(0)
        entete = self.fichier.read(5)

        # Nouveau format
        if entete[:4] == MAGIC:
            self.version = decoder_entete_fichier(entete)

        # Ancien format
        else:
            if not entete or entete[0] not in (1, 2):
                raise CorruptionError("Format de fichier invalide")

            self.version = 1

    def compact(self) -> None:

        chemin = os.path.abspath(self.chemin)
        dossier = os.path.dirname(chemin)
        chemin_temporaire = None

        try:
            # Création du fichier temporaire
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=dossier,
                delete=False
            ) as fichier_temporaire:

                chemin_temporaire = fichier_temporaire.name

                fichier_temporaire.write(encoder_entete_fichier())

                # Copie des données encore actives
                for cle in self.index:
                    valeur = self.get(cle)

                    if valeur is None:
                        raise CorruptionError("Index incohérent")

                    record = encoder_enregistrement(cle, valeur)
                    print("Taille du reocord :", len(record))
                    fichier_temporaire.write(record)

                # Synchronisation des données
                fichier_temporaire.flush()
                os.fsync(fichier_temporaire.fileno())

            # Remplacement atomique
            self.fichier.close()

            try:
                os.replace(chemin_temporaire, chemin)
            finally:
                self.fichier = open(chemin, "a+b")

            # Actualisation du format et de l'index
            self.version = VERSION
            self.index.clear()
            self._reconstruire_index()

        finally:
            # Nettoyage du fichier temporaire
            if chemin_temporaire is not None:
                if os.path.exists(chemin_temporaire):
                    os.remove(chemin_temporaire)