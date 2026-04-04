"""Analyse des fichiers .DAT Pervasive/Btrieve."""

import os
import struct


def analyze_dat(filepath):
    """Analyse un fichier .DAT Btrieve et retourne un résumé technique.

    Returns:
        Dictionnaire contenant :
        - fichier : nom du fichier
        - taille : taille en octets
        - est_btrieve : booléen
        - magic_bytes : premiers octets en hex
        - chaines_lisibles : liste des chaînes extraites
        - resume : texte de synthèse
    """
    if not os.path.isfile(filepath):
        return {"fichier": filepath, "erreur": "Fichier introuvable"}

    nom = os.path.basename(filepath)
    taille = os.path.getsize(filepath)

    try:
        with open(filepath, "rb") as f:
            data = f.read()
    except IOError as e:
        return {"fichier": nom, "erreur": str(e)}

    magic = data[:16] if len(data) >= 16 else data
    est_btrieve = _detecter_btrieve(data)
    chaines = _extraire_chaines_lisibles(data)

    info_structure = _analyser_structure(data)

    resume = (
        f"Fichier: {nom}\n"
        f"Taille: {taille:,} octets\n"
        f"Format Btrieve: {'Oui' if est_btrieve else 'Non confirme'}\n"
        f"Magic bytes: {magic.hex(' ')}\n"
        f"Chaines lisibles: {len(chaines)}\n"
        f"Structure: {info_structure}\n"
    )

    return {
        "fichier": nom,
        "taille": taille,
        "est_btrieve": est_btrieve,
        "magic_bytes": magic.hex(" "),
        "chaines_lisibles": chaines,
        "nb_chaines": len(chaines),
        "structure": info_structure,
        "resume": resume,
    }


def _detecter_btrieve(data):
    """Détecte si le fichier est au format Btrieve via signatures connues.

    Les fichiers Btrieve ont généralement une page de header de 4096 octets
    avec des signatures spécifiques.
    """
    if len(data) < 4:
        return False

    # Vérifier la taille de page typique Btrieve (multiple de 512)
    if len(data) >= 4096:
        # Byte 0-1 : version du fichier Btrieve
        version = struct.unpack_from("<H", data, 0)[0]
        if version in (0x0000, 0x0600, 0x0700, 0x0800, 0x0900, 0x0A00):
            return True

    # Vérifier les patterns récurrents typiques Btrieve
    # Les fichiers Btrieve ont souvent des pages de taille fixe
    tailles_page = [512, 1024, 1536, 2048, 4096]
    for taille_page in tailles_page:
        if len(data) > taille_page * 2 and len(data) % taille_page == 0:
            return True

    return False


def _extraire_chaines_lisibles(data, longueur_min=4):
    """Extrait les chaînes de caractères lisibles du fichier binaire."""
    chaines = []
    courante = []

    for octet in data:
        if 32 <= octet <= 126 or octet in (0xE0, 0xE9, 0xE8, 0xEA, 0xEE,
                                             0xF4, 0xFB, 0xE7, 0xC9):
            if 32 <= octet <= 126:
                courante.append(chr(octet))
            else:
                # Caractères accentués Latin-1
                courante.append(bytes([octet]).decode("latin-1", errors="replace"))
        else:
            if len(courante) >= longueur_min:
                chaines.append("".join(courante))
            courante = []

    if len(courante) >= longueur_min:
        chaines.append("".join(courante))

    return chaines


def _analyser_structure(data):
    """Tente de détecter la structure interne du fichier."""
    if len(data) < 512:
        return "Fichier trop petit pour analyse structurelle"

    # Chercher la taille de page
    for taille in [4096, 2048, 1536, 1024, 512]:
        if len(data) % taille == 0:
            nb_pages = len(data) // taille
            return f"{nb_pages} pages de {taille} octets"

    return f"Structure non standard ({len(data)} octets)"
