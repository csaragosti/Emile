"""Extraction des rendez-vous depuis les fichiers AGENDA_*.bak."""

import glob
import os
import re

from config import AGENDA_BAK_PATTERN


def extract_agenda(source_dir):
    """Extrait les rendez-vous depuis les fichiers AGENDA_*.bak.

    Parcourt chaque fichier .bak, lit les lignes structurées et extrait
    les champs de rendez-vous par détection de motifs.

    Returns:
        Liste de dictionnaires avec les champs agenda.
    """
    pattern = os.path.join(source_dir, AGENDA_BAK_PATTERN)
    fichiers = sorted(glob.glob(pattern))
    resultats = []

    if not fichiers:
        print(f"  Aucun fichier AGENDA_*.bak trouve dans {source_dir}")
        return resultats

    for filepath in fichiers:
        nom_fichier = os.path.basename(filepath)
        print(f"  Traitement de {nom_fichier}...")
        lignes = _lire_fichier_bak(filepath)
        rdvs = _parser_lignes_agenda(lignes, nom_fichier)
        resultats.extend(rdvs)
        print(f"    {len(rdvs)} rendez-vous extraits")

    return resultats


def _lire_fichier_bak(filepath):
    """Lit un fichier .bak et retourne les lignes non vides."""
    lignes = []
    encodings = ["utf-8", "latin-1", "cp1252"]

    for enc in encodings:
        try:
            with open(filepath, "r", encoding=enc, errors="replace") as f:
                lignes = [l.strip() for l in f if l.strip()]
            break
        except (UnicodeDecodeError, IOError):
            continue

    return lignes


def _parser_lignes_agenda(lignes, source_fichier):
    """Parse les lignes d'un fichier agenda .bak en enregistrements RDV.

    Détecte les lignes contenant des données de rendez-vous via des
    patterns de date, heure et identifiants numériques.
    """
    resultats = []

    # Pattern date : formats courants (JJ/MM/AAAA, AAAA-MM-JJ, JJMMAAAA)
    re_date = re.compile(
        r"(\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2}|\d{8})"
    )
    # Pattern heure : HH:MM ou HHMM
    re_heure = re.compile(r"(\d{2}:\d{2}|\d{4})")

    for ligne in lignes:
        # Séparer par tabulation, point-virgule ou pipe
        champs = re.split(r"[\t;|]", ligne)
        champs = [c.strip() for c in champs if c.strip()]

        if len(champs) < 3:
            continue

        rdv = _extraire_rdv(champs, re_date, re_heure, source_fichier)
        if rdv:
            resultats.append(rdv)

    return resultats


def _extraire_rdv(champs, re_date, re_heure, source_fichier):
    """Tente d'extraire un enregistrement RDV depuis une liste de champs."""
    date_rdv = ""
    heure_rdv = ""

    # Chercher une date dans les premiers champs
    for i, champ in enumerate(champs[:5]):
        match = re_date.search(champ)
        if match:
            date_rdv = match.group(1)
            # Chercher l'heure dans le champ suivant
            if i + 1 < len(champs):
                match_h = re_heure.search(champs[i + 1])
                if match_h:
                    heure_rdv = match_h.group(1)
            break

    if not date_rdv:
        return None

    # Mapper les champs restants par position
    def champ_ou_vide(index):
        return champs[index] if index < len(champs) else ""

    return {
        "date_rdv": date_rdv,
        "heure_rdv": heure_rdv,
        "patient_id": champ_ou_vide(2),
        "praticien_id": champ_ou_vide(3),
        "duree_minutes": champ_ou_vide(4),
        "index_rdv": champ_ou_vide(5),
        "ft": champ_ou_vide(6),
        "operation_metier": champ_ou_vide(7),
        "operation_technique": champ_ou_vide(8),
        "memo": champ_ou_vide(9),
        "source_fichier": source_fichier,
    }
