"""Génération du rapport global d'extraction."""

import os
from datetime import datetime

from config import ENCODING


def generer_rapport(stats, export_dir):
    """Génère un rapport texte résumant l'extraction.

    Args:
        stats: Dictionnaire contenant les statistiques d'extraction.
            Clés attendues :
            - nb_agenda : nombre de RDV extraits
            - nb_patients : nombre de patients extraits
            - nb_actes_textes : nombre d'actes textes
            - nb_actes_codes : nombre d'actes codes
            - fichiers_traites : liste des fichiers traités
            - analyses_dat : liste des résumés d'analyse .DAT
            - erreurs : liste des erreurs rencontrées
        export_dir: Répertoire de sortie pour le rapport.
    """
    os.makedirs(export_dir, exist_ok=True)
    filepath = os.path.join(export_dir, "rapport_extraction.txt")

    now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    lignes = [
        "=" * 60,
        "RAPPORT D'EXTRACTION PERVASIVE / BTRIEVE",
        f"Date : {now}",
        "=" * 60,
        "",
        "RESUME",
        "-" * 40,
        f"Rendez-vous agenda : {stats.get('nb_agenda', 0)}",
        f"Patients           : {stats.get('nb_patients', 0)}",
        f"Actes (textes)     : {stats.get('nb_actes_textes', 0)}",
        f"Actes (codes)      : {stats.get('nb_actes_codes', 0)}",
        "",
        "FICHIERS TRAITES",
        "-" * 40,
    ]

    for f in stats.get("fichiers_traites", []):
        lignes.append(f"  - {f}")

    lignes.append("")

    # Analyses .DAT
    analyses = stats.get("analyses_dat", [])
    if analyses:
        lignes.append("ANALYSES FICHIERS .DAT")
        lignes.append("-" * 40)
        for analyse in analyses:
            lignes.append(analyse.get("resume", ""))
            lignes.append("")

    # Erreurs
    erreurs = stats.get("erreurs", [])
    if erreurs:
        lignes.append("ERREURS")
        lignes.append("-" * 40)
        for err in erreurs:
            lignes.append(f"  ! {err}")
        lignes.append("")

    lignes.extend([
        "=" * 60,
        "Fin du rapport",
        "=" * 60,
    ])

    with open(filepath, "w", encoding=ENCODING) as f:
        f.write("\n".join(lignes))

    print(f"\nRapport genere : {filepath}")
