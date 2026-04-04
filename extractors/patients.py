"""Extraction des patients depuis LESPAT.DAT — fichier maître."""

import os
import re
from collections import Counter

from config import LESPAT_FILENAME


def extract_patients(source_dir):
    """Extrait les patients depuis LESPAT.DAT.

    C'est le fichier maître : chaque patient_id trouvé ici sert de
    clé de jointure avec tous les autres fichiers.

    Returns:
        Liste de dictionnaires avec les champs patients de base.
    """
    filepath = os.path.join(source_dir, LESPAT_FILENAME)

    if not os.path.isfile(filepath):
        print(f"  ERREUR : {LESPAT_FILENAME} introuvable dans {source_dir}")
        return []

    print(f"  Lecture de {LESPAT_FILENAME}...")

    try:
        with open(filepath, "rb") as f:
            data = f.read()
    except IOError as e:
        print(f"  Erreur lecture : {e}")
        return []

    chaines = _extraire_chaines(data, longueur_min=3)
    patients = _detecter_patients(chaines)
    patients = _deduplicer_patients(patients)

    print(f"  {len(patients)} patients extraits")
    return patients


def get_all_patient_ids(patients):
    """Retourne l'ensemble des patient_id du fichier maître."""
    return {p["patient_id"] for p in patients}


def _extraire_chaines(data, longueur_min=3):
    """Extrait les chaînes de caractères lisibles d'un flux binaire."""
    chaines = []
    chaine_courante = []

    for octet in data:
        if 32 <= octet <= 126:
            chaine_courante.append(chr(octet))
        else:
            if len(chaine_courante) >= longueur_min:
                chaines.append("".join(chaine_courante))
            chaine_courante = []

    if len(chaine_courante) >= longueur_min:
        chaines.append("".join(chaine_courante))

    return chaines


def _detecter_patients(chaines):
    """Détecte les enregistrements patients par motifs récurrents."""
    patients = []
    re_id = re.compile(r"^\d{1,10}$")
    re_nom = re.compile(r"^[A-Z\s\-]{2,}$")

    i = 0
    while i < len(chaines) - 1:
        chaine = chaines[i].strip()

        if re_id.match(chaine):
            patient_id = chaine
            nom = ""
            prenom = ""
            codes = []

            j = i + 1
            while j < min(i + 6, len(chaines)):
                suivant = chaines[j].strip()
                if re_nom.match(suivant) and not nom:
                    nom = suivant
                elif suivant and not prenom and nom:
                    prenom = suivant
                    break
                elif suivant:
                    codes.append(suivant)
                j += 1

            if nom:
                patients.append({
                    "patient_id": patient_id,
                    "nom": nom,
                    "prenom": prenom,
                    "code_a": codes[0] if len(codes) > 0 else "",
                    "code_b": codes[1] if len(codes) > 1 else "",
                    "code_c": codes[2] if len(codes) > 2 else "",
                })
                i = j + 1
                continue

        i += 1

    return patients


def _deduplicer_patients(patients):
    """Déduplique les patients par patient_id."""
    par_id = {}
    for p in patients:
        pid = p["patient_id"]
        if pid not in par_id:
            par_id[pid] = p
    return list(par_id.values())
