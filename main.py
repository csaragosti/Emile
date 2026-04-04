"""Point d'entrée principal — Extraction Pervasive/Btrieve.

Logique :
1. Extraire les patients depuis LESPAT.DAT (fichier maître)
2. Scanner TOUS les fichiers du répertoire source
3. Exporter chaque fichier dans un CSV individuel
4. Générer l'index maître : 1 ligne/patient, 1 colonne/fichier source
5. Générer le rapport

Usage : python main.py
"""

import os
import sys

from config import SOURCE_DIR, EXPORT_DIR, LESPAT_FILENAME
from extractors.patients import extract_patients
from extractors.scanner import lister_fichiers, extraire_donnees_fichier
from extractors.index_maitre import generer_index_maitre
from exporters.csv_export import export_csv
from rapport import generer_rapport


def main():
    print("=" * 50)
    print("EXTRACTION PERVASIVE / BTRIEVE")
    print(f"Source : {SOURCE_DIR}")
    print(f"Export : {EXPORT_DIR}")
    print("=" * 50)

    if not os.path.isdir(SOURCE_DIR):
        print(f"\nERREUR : Repertoire source introuvable : {SOURCE_DIR}")
        sys.exit(1)

    os.makedirs(EXPORT_DIR, exist_ok=True)

    stats = {
        "nb_patients": 0,
        "fichiers_scannes": [],
        "fichiers_avec_ids": [],
        "nb_csv_generes": 0,
        "erreurs": [],
    }

    # --- Étape 1 : Extraction du fichier maître patients ---
    print("\n[1/4] Extraction du fichier maitre (LESPAT.DAT)...")
    try:
        patients = extract_patients(SOURCE_DIR)
        stats["nb_patients"] = len(patients)
        if patients:
            filepath = os.path.join(EXPORT_DIR, "patients_maitre.csv")
            from config import PATIENTS_BASE_FIELDS
            export_csv(patients, filepath, PATIENTS_BASE_FIELDS)
            stats["nb_csv_generes"] += 1
        else:
            print("  ATTENTION : Aucun patient extrait de LESPAT.DAT")
    except Exception as e:
        msg = f"Erreur extraction LESPAT : {e}"
        print(f"  ! {msg}")
        stats["erreurs"].append(msg)
        patients = []

    # --- Étape 2 : Scanner tous les fichiers ---
    print("\n[2/4] Scan de tous les fichiers...")
    fichiers = lister_fichiers(SOURCE_DIR)
    print(f"  {len(fichiers)} fichiers trouves")

    resultats_scan = []
    for filepath in fichiers:
        nom = os.path.basename(filepath)

        # Ne pas re-scanner LESPAT (déjà traité comme maître)
        if nom.upper() == LESPAT_FILENAME.upper():
            continue

        print(f"\n  Scan de {nom}...")
        resultat = extraire_donnees_fichier(filepath)

        info = {
            "nom_fichier": nom,
            "type_lecture": resultat["type_lecture"],
            "nb_lignes": len(resultat["lignes"]),
            "nb_patient_ids": len(resultat["patient_ids"]),
            "erreur": resultat["erreur"],
        }
        stats["fichiers_scannes"].append(info)
        resultats_scan.append(resultat)

        if resultat["erreur"]:
            print(f"    ERREUR : {resultat['erreur']}")
        else:
            print(
                f"    {len(resultat['lignes'])} enregistrements, "
                f"{len(resultat['patient_ids'])} patient_ids, "
                f"lecture {resultat['type_lecture']}"
            )

    # --- Étape 3 : Exporter chaque fichier en CSV individuel ---
    print("\n[3/4] Export des CSV individuels...")
    for resultat in resultats_scan:
        nom = resultat["nom_fichier"]
        lignes = resultat["lignes"]
        colonnes = resultat["colonnes"]

        if not lignes:
            print(f"  {nom} : aucune donnee, ignore")
            continue

        # Nom du CSV : nom du fichier source sans extension + .csv
        nom_base = os.path.splitext(nom)[0]
        csv_path = os.path.join(EXPORT_DIR, f"{nom_base}.csv")
        export_csv(lignes, csv_path, colonnes)
        stats["nb_csv_generes"] += 1

    # --- Étape 4 : Générer l'index maître ---
    print("\n[4/4] Generation de l'index maitre...")
    fichiers_avec_ids = [
        r["nom_fichier"] for r in resultats_scan
        if r["patient_ids"]
    ]
    stats["fichiers_avec_ids"] = sorted(fichiers_avec_ids)

    if patients:
        generer_index_maitre(patients, resultats_scan, EXPORT_DIR)
    else:
        print("  Pas de patients, index maitre non genere")

    # --- Rapport ---
    generer_rapport(stats, EXPORT_DIR)

    # --- Résumé console ---
    print("\n" + "=" * 50)
    print("RESUME")
    print("-" * 30)
    print(f"  Patients (maitre)       : {stats['nb_patients']}")
    print(f"  Fichiers scannes        : {len(stats['fichiers_scannes'])}")
    print(f"  Fichiers avec patient_id: {len(stats['fichiers_avec_ids'])}")
    print(f"  CSV generes             : {stats['nb_csv_generes']}")
    if stats["erreurs"]:
        print(f"  Erreurs                 : {len(stats['erreurs'])}")
    print(f"\nExports dans : {EXPORT_DIR}")
    print("=" * 50)


if __name__ == "__main__":
    main()
