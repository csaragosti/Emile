"""Extraction des patients depuis les fichiers LESPAT*.*."""

import glob
import os
import re
from collections import Counter

from config import PATIENTS_PATTERN


def extract_patients(source_dir):
    """Extrait les patients depuis les fichiers LESPAT*.*.

    Utilise la détection de motifs récurrents dans les fichiers binaires
    pour identifier les enregistrements patients.

    Returns:
        Liste de dictionnaires avec les champs patients.
    """
    pattern = os.path.join(source_dir, PATIENTS_PATTERN)
    fichiers = sorted(glob.glob(pattern))
    resultats = []

    if not fichiers:
        print(f"  Aucun fichier LESPAT*.* trouve dans {source_dir}")
        return resultats

    for filepath in fichiers:
        nom_fichier = os.path.basename(filepath)
        print(f"  Traitement de {nom_fichier}...")
        patients = _extraire_patients_fichier(filepath, nom_fichier)
        resultats.extend(patients)
        print(f"    {len(patients)} patients extraits")

    # Dédupliquer et compter les occurrences
    resultats = _deduplicer_patients(resultats)
    return resultats


def _extraire_patients_fichier(filepath, source_fichier):
    """Extrait les patients d'un fichier LESPAT par analyse binaire."""
    try:
        with open(filepath, "rb") as f:
            data = f.read()
    except IOError as e:
        print(f"    Erreur lecture {filepath}: {e}")
        return []

    # Extraire les chaînes lisibles (séquences d'au moins 3 caractères imprimables)
    chaines = _extraire_chaines(data, longueur_min=3)

    # Détecter les blocs patients par motifs récurrents
    patients = _detecter_patients(chaines, source_fichier)
    return patients


def _extraire_chaines(data, longueur_min=3):
    """Extrait les chaînes de caractères lisibles d'un flux binaire."""
    chaines = []
    chaine_courante = []

    for octet in data:
        if 32 <= octet <= 126:  # Caractères ASCII imprimables
            chaine_courante.append(chr(octet))
        else:
            if len(chaine_courante) >= longueur_min:
                chaines.append("".join(chaine_courante))
            chaine_courante = []

    if len(chaine_courante) >= longueur_min:
        chaines.append("".join(chaine_courante))

    return chaines


def _detecter_patients(chaines, source_fichier):
    """Détecte les enregistrements patients dans une liste de chaînes.

    Recherche des patterns : identifiant numérique suivi de nom/prénom
    en majuscules.
    """
    patients = []
    re_id = re.compile(r"^\d{1,10}$")
    re_nom = re.compile(r"^[A-Z\s\-]{2,}$")

    i = 0
    while i < len(chaines) - 1:
        chaine = chaines[i].strip()

        # Pattern : ID numérique suivi d'un nom en majuscules
        if re_id.match(chaine):
            patient_id = chaine
            nom = ""
            prenom = ""
            codes = []

            # Chercher nom et prénom dans les chaînes suivantes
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
                    "occurrences_extraction": 1,
                    "source_fichier": source_fichier,
                })
                i = j + 1
                continue

        i += 1

    return patients


def _deduplicer_patients(patients):
    """Déduplique les patients par patient_id et compte les occurrences."""
    par_id = {}
    compteur = Counter()

    for p in patients:
        pid = p["patient_id"]
        compteur[pid] += 1
        if pid not in par_id:
            par_id[pid] = p

    for pid, count in compteur.items():
        if pid in par_id:
            par_id[pid]["occurrences_extraction"] = count

    return list(par_id.values())
