class PyKV:

    def __init__(self, chemin):
        self.chemin = chemin
        self.index = {}
        self.fichier = open(chemin, "a+b")

        try:
            self._initialiser_format()  # Nouvelle ligne
            self._reconstruire_index()
        except Exception:
            self.fichier.close()
            raise