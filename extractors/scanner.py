"""Scanner universel : parcourt TOUS les fichiers du répertoire source.

Pour chaque fichier, tente d'en extraire des données structurées
et cherche des identifiants patients (patient_id).
"""

import glob
import os
import re
import struct

from config import EXTENSIONS_SCAN, MIN_STRING_LENGTH


def lister_fichiers(source_dir):
    """Liste tous les fichiers exploitables dans le répertoire source.

    Returns:
        Liste de chemins absolus, triés par nom.
    """
    fichiers = []
    for entry in os.listdir(source_dir):
        chemin = os.path.join(source_dir, entry)
        if os.path.isfile(chemin):
            # Prendre tous les fichiers avec les extensions cibles
            _, ext = os.path.splitext(entry)
            if ext.lower() in [e.lower() for e in EXTENSIONS_SCAN]:
                fichiers.append(chemin)
    return sorted(fichiers)


def extraire_donnees_fichier(filepath):
    """Extrait les données d'un fichier quelconque (.DAT ou .bak).

    Tente d'abord une lecture texte structurée (pour les .bak),
    puis une extraction binaire (pour les .DAT).

    Returns:
        dict avec :
        - nom_fichier : str
        - type_lecture : "texte" ou "binaire"
        - lignes : list[dict] (enregistrements extraits)
        - patient_ids : set d'IDs patients trouvés
        - colonnes : list[str] (noms des colonnes détectées)
        - erreur : str ou None
    """
    nom = os.path.basename(filepath)
    resultat = {
        "nom_fichier": nom,
        "type_lecture": None,
        "lignes": [],
        "patient_ids": set(),
        "colonnes": [],
        "erreur": None,
    }

    try:
        taille = os.path.getsize(filepath)
        if taille == 0:
            resultat["erreur"] = "Fichier vide"
            return resultat

        # Tenter lecture texte d'abord (.bak sont souvent lisibles)
        lignes_texte = _lire_comme_texte(filepath)
        if lignes_texte and _est_structuree(lignes_texte):
            resultat["type_lecture"] = "texte"
            lignes, colonnes = _parser_texte_structure(lignes_texte, nom)
            resultat["lignes"] = lignes
            resultat["colonnes"] = colonnes
        else:
            # Lecture binaire pour les .DAT
            resultat["type_lecture"] = "binaire"
            lignes, colonnes = _extraire_binaire(filepath, nom)
            resultat["lignes"] = lignes
            resultat["colonnes"] = colonnes

        # Chercher les patient_ids dans les données extraites
        resultat["patient_ids"] = _trouver_patient_ids(resultat["lignes"])

    except Exception as e:
        resultat["erreur"] = str(e)

    return resultat


def _lire_comme_texte(filepath):
    """Tente de lire le fichier comme du texte."""
    encodings = ["utf-8", "latin-1", "cp1252"]
    for enc in encodings:
        try:
            with open(filepath, "r", encoding=enc, errors="strict") as f:
                contenu = f.read(8192)  # Lire un échantillon
                # Si plus de 20% de caractères non imprimables, c'est du binaire
                non_imprimables = sum(
                    1 for c in contenu
                    if ord(c) < 32 and c not in "\n\r\t"
                )
                if len(contenu) > 0 and non_imprimables / len(contenu) > 0.2:
                    continue

            # Re-lire tout le fichier
            with open(filepath, "r", encoding=enc, errors="replace") as f:
                return [l.strip() for l in f if l.strip()]
        except (UnicodeDecodeError, IOError):
            continue
    return []


def _est_structuree(lignes, seuil=0.3):
    """Vérifie si les lignes semblent structurées (séparateurs récurrents)."""
    if len(lignes) < 2:
        return False

    # Compter les lignes avec des séparateurs
    separateurs = ["\t", ";", "|"]
    for sep in separateurs:
        nb_avec_sep = sum(1 for l in lignes[:50] if sep in l)
        if nb_avec_sep / min(len(lignes), 50) > seuil:
            return True

    return False


def _detecter_separateur(lignes):
    """Détecte le séparateur le plus fréquent."""
    candidats = {"\t": 0, ";": 0, "|": 0}
    for ligne in lignes[:50]:
        for sep in candidats:
            candidats[sep] += ligne.count(sep)

    meilleur = max(candidats, key=candidats.get)
    return meilleur if candidats[meilleur] > 0 else "\t"


def _parser_texte_structure(lignes, source_fichier):
    """Parse des lignes de texte structurées en liste de dicts."""
    sep = _detecter_separateur(lignes)
    resultats = []

    # Déterminer le nombre de colonnes (mode de la distribution)
    nb_cols_list = [len(l.split(sep)) for l in lignes[:100]]
    if not nb_cols_list:
        return [], []

    nb_cols = max(set(nb_cols_list), key=nb_cols_list.count)

    # Générer des noms de colonnes
    colonnes = [f"col_{i}" for i in range(nb_cols)]
    colonnes.append("source_fichier")

    for ligne in lignes:
        champs = [c.strip() for c in ligne.split(sep)]

        # Ignorer les lignes avec un nombre de colonnes très différent
        if len(champs) < max(1, nb_cols - 2):
            continue

        enreg = {}
        for i in range(nb_cols):
            enreg[f"col_{i}"] = champs[i] if i < len(champs) else ""
        enreg["source_fichier"] = source_fichier
        resultats.append(enreg)

    return resultats, colonnes


def _extraire_binaire(filepath, source_fichier):
    """Extrait les données d'un fichier binaire par détection de chaînes."""
    try:
        with open(filepath, "rb") as f:
            data = f.read()
    except IOError:
        return [], []

    chaines = _extraire_chaines(data)
    if not chaines:
        return [], []

    # Regrouper les chaînes en enregistrements
    # Heuristique : les enregistrements sont séparés par des gaps de null bytes
    enregistrements = _regrouper_en_enregistrements(data, source_fichier)

    if enregistrements:
        # Déterminer le nombre max de champs
        max_champs = max(len(e) - 1 for e in enregistrements)  # -1 pour source_fichier
        colonnes = [f"col_{i}" for i in range(max_champs)]
        colonnes.append("source_fichier")
        return enregistrements, colonnes

    # Fallback : chaque chaîne comme une ligne à une colonne
    colonnes = ["contenu", "source_fichier"]
    resultats = [
        {"contenu": c, "source_fichier": source_fichier}
        for c in chaines
    ]
    return resultats, colonnes


def _extraire_chaines(data, longueur_min=None):
    """Extrait les chaînes ASCII lisibles d'un flux binaire."""
    if longueur_min is None:
        longueur_min = MIN_STRING_LENGTH

    chaines = []
    courante = []

    for octet in data:
        # ASCII imprimable + accents Latin-1 courants
        if 32 <= octet <= 126 or octet in (
            0xC0, 0xC9, 0xC8, 0xCA, 0xCB, 0xCE, 0xCF, 0xD4,
            0xD9, 0xDB, 0xDC, 0xE0, 0xE2, 0xE7, 0xE8, 0xE9,
            0xEA, 0xEB, 0xEE, 0xEF, 0xF4, 0xF9, 0xFB, 0xFC,
        ):
            if 32 <= octet <= 126:
                courante.append(chr(octet))
            else:
                courante.append(bytes([octet]).decode("latin-1", errors="replace"))
        else:
            if len(courante) >= longueur_min:
                chaines.append("".join(courante))
            courante = []

    if len(courante) >= longueur_min:
        chaines.append("".join(courante))

    return chaines


def _regrouper_en_enregistrements(data, source_fichier):
    """Regroupe les données binaires en enregistrements.

    Détecte les blocs de données séparés par des séquences de null bytes
    et regroupe les chaînes proches en enregistrements.
    """
    enregistrements = []
    position = 0
    chaine_courante = []
    chaines_bloc = []
    null_count = 0
    SEUIL_NULL = 4  # Nombre de nulls consécutifs pour séparer des blocs

    for i, octet in enumerate(data):
        if octet == 0:
            null_count += 1
            if chaine_courante and len(chaine_courante) >= MIN_STRING_LENGTH:
                chaines_bloc.append("".join(chaine_courante))
            chaine_courante = []

            if null_count >= SEUIL_NULL and chaines_bloc:
                enreg = {}
                for j, val in enumerate(chaines_bloc):
                    enreg[f"col_{j}"] = val
                enreg["source_fichier"] = source_fichier
                enregistrements.append(enreg)
                chaines_bloc = []
        else:
            null_count = 0
            if 32 <= octet <= 126 or octet in (
                0xE0, 0xE9, 0xE8, 0xEA, 0xEE, 0xF4, 0xFB, 0xE7, 0xC9,
            ):
                if 32 <= octet <= 126:
                    chaine_courante.append(chr(octet))
                else:
                    chaine_courante.append(
                        bytes([octet]).decode("latin-1", errors="replace")
                    )
            else:
                if chaine_courante and len(chaine_courante) >= MIN_STRING_LENGTH:
                    chaines_bloc.append("".join(chaine_courante))
                chaine_courante = []

    # Dernier bloc
    if chaine_courante and len(chaine_courante) >= MIN_STRING_LENGTH:
        chaines_bloc.append("".join(chaine_courante))
    if chaines_bloc:
        enreg = {}
        for j, val in enumerate(chaines_bloc):
            enreg[f"col_{j}"] = val
        enreg["source_fichier"] = source_fichier
        enregistrements.append(enreg)

    return enregistrements


def _trouver_patient_ids(lignes):
    """Cherche des identifiants patients dans les enregistrements extraits.

    Recherche des valeurs numériques qui pourraient être des patient_id
    dans toutes les colonnes de chaque enregistrement.
    """
    ids = set()
    re_id = re.compile(r"^\d{1,10}$")

    for enreg in lignes:
        for cle, valeur in enreg.items():
            if cle == "source_fichier":
                continue
            valeur_str = str(valeur).strip()
            if re_id.match(valeur_str) and len(valeur_str) >= 1:
                ids.add(valeur_str)

    return ids
