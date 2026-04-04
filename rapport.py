"""Génération du rapport global d'extraction."""

import os
from datetime import datetime

from config import ENCODING


def generer_rapport(stats, export_dir):
    """Génère un rapport texte résumant l'extraction complète.

    Args:
        stats: Dictionnaire contenant :
            - nb_patients : nombre de patients dans le fichier maître
            - fichiers_scannes : liste de dicts par fichier scanné
            - fichiers_avec_ids : liste des fichiers contenant des patient_ids
            - nb_csv_generes : nombre de CSV exportés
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
        f"Patients (fichier maitre)  : {stats.get('nb_patients', 0)}",
        f"Fichiers scannes           : {len(stats.get('fichiers_scannes', []))}",
        f"Fichiers avec patient_ids  : {len(stats.get('fichiers_avec_ids', []))}",
        f"CSV generes                : {stats.get('nb_csv_generes', 0)}",
        "",
    ]

    # Détail par fichier scanné
    lignes.append("DETAIL PAR FICHIER")
    lignes.append("-" * 40)
    for f in stats.get("fichiers_scannes", []):
        nom = f.get("nom_fichier", "?")
        type_l = f.get("type_lecture", "?")
        nb_lignes = f.get("nb_lignes", 0)
        nb_ids = f.get("nb_patient_ids", 0)
        erreur = f.get("erreur")
        if erreur:
            lignes.append(f"  {nom} : ERREUR - {erreur}")
        else:
            lignes.append(
                f"  {nom} : {nb_lignes} enregistrements, "
                f"{nb_ids} patient_ids, lecture {type_l}"
            )
    lignes.append("")

    # Fichiers contenant des patient_ids
    fichiers_ids = stats.get("fichiers_avec_ids", [])
    if fichiers_ids:
        lignes.append("FICHIERS AVEC PATIENT_IDS (colonnes de l'index maitre)")
        lignes.append("-" * 40)
        for nom in fichiers_ids:
            lignes.append(f"  - {nom}")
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
