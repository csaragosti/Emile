"""Extraction des actes depuis les fichiers ACTES_*.bak."""

import glob
import os
import re

from config import ACTES_BAK_PATTERN


def extract_actes(source_dir):
    """Extrait les actes depuis les fichiers ACTES_*.bak.

    Returns:
        Tuple (actes_textes, actes_codes) : deux listes de dictionnaires.
    """
    pattern = os.path.join(source_dir, ACTES_BAK_PATTERN)
    fichiers = sorted(glob.glob(pattern))
    actes_textes = []
    actes_codes = []

    if not fichiers:
        print(f"  Aucun fichier ACTES_*.bak trouve dans {source_dir}")
        return actes_textes, actes_codes

    for filepath in fichiers:
        nom_fichier = os.path.basename(filepath)
        print(f"  Traitement de {nom_fichier}...")
        textes, codes = _parser_actes_fichier(filepath, nom_fichier)
        actes_textes.extend(textes)
        actes_codes.extend(codes)
        print(f"    {len(textes)} actes textes, {len(codes)} actes codes")

    return actes_textes, actes_codes


def _parser_actes_fichier(filepath, source_fichier):
    """Parse un fichier ACTES_*.bak pour extraire textes et codes."""
    lignes = _lire_fichier_bak(filepath)
    actes_textes = []
    actes_codes = []

    # Pattern code acte : lettres + chiffres (ex: CCAM, NGAP)
    re_code = re.compile(r"^[A-Z]{1,4}\d{3,6}$")
    # Pattern référence numérique
    re_ref = re.compile(r"^\d+$")

    for ligne in lignes:
        champs = re.split(r"[\t;|]", ligne)
        champs = [c.strip() for c in champs if c.strip()]

        if len(champs) < 2:
            continue

        code = champs[0]

        # Acte avec texte descriptif
        if len(champs) >= 2 and not re_ref.match(champs[1]):
            actes_textes.append({
                "code_acte": code,
                "texte_acte": champs[1],
                "reference_patient": champs[2] if len(champs) > 2 else "",
            })

        # Acte avec référence numérique
        if re_code.match(code) or re_ref.match(code):
            for champ in champs[1:]:
                if re_ref.match(champ):
                    actes_codes.append({
                        "code_acte": code,
                        "reference": champ,
                    })
                    break

    return actes_textes, actes_codes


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
