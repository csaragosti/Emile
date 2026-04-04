"""Génération du fichier index maître.

Construit un CSV avec une ligne par patient et une colonne par fichier
source trouvé. Chaque cellule contient le nom du fichier si le patient_id
y a été trouvé, vide sinon.

Ce fichier permet de reconstruire les données patient par patient en
allant chercher dans les CSV individuels.
"""

import csv
import os

from config import CSV_SEPARATOR, ENCODING, PATIENTS_BASE_FIELDS


def generer_index_maitre(patients, resultats_scan, export_dir):
    """Génère le fichier index_maitre.csv.

    Args:
        patients: Liste de dicts patients (depuis LESPAT).
        resultats_scan: Liste de dicts retournés par scanner.extraire_donnees_fichier().
        export_dir: Répertoire de sortie.

    Returns:
        Chemin du fichier généré.
    """
    os.makedirs(export_dir, exist_ok=True)
    filepath = os.path.join(export_dir, "index_maitre.csv")

    # Collecter les noms de fichiers qui contiennent des patient_ids
    fichiers_avec_ids = []
    mapping_fichier_ids = {}  # nom_fichier -> set(patient_ids trouvés)

    for res in resultats_scan:
        nom = res["nom_fichier"]
        ids = res.get("patient_ids", set())
        if ids:
            fichiers_avec_ids.append(nom)
            mapping_fichier_ids[nom] = ids

    fichiers_avec_ids.sort()

    # Construire les colonnes : champs patients de base + une colonne par fichier
    colonnes = list(PATIENTS_BASE_FIELDS) + fichiers_avec_ids

    # Construire les lignes
    lignes = []
    for patient in patients:
        pid = patient["patient_id"]
        ligne = {}

        # Colonnes de base
        for champ in PATIENTS_BASE_FIELDS:
            ligne[champ] = patient.get(champ, "")

        # Colonnes fichiers : nom du fichier si le patient y apparaît
        for nom_fichier in fichiers_avec_ids:
            ids_dans_fichier = mapping_fichier_ids.get(nom_fichier, set())
            ligne[nom_fichier] = nom_fichier if pid in ids_dans_fichier else ""

        lignes.append(ligne)

    # Écrire le CSV
    with open(filepath, "w", newline="", encoding=ENCODING) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=colonnes,
            delimiter=CSV_SEPARATOR,
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(lignes)

    nb_fichiers = len(fichiers_avec_ids)
    print(f"  -> Index maitre : {len(lignes)} patients x {nb_fichiers} fichiers")
    print(f"  -> {filepath}")

    return filepath
