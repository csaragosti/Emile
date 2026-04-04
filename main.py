"""Point d'entrée principal — Extraction Pervasive/Btrieve.

Usage : python main.py
"""

import os
import sys

from config import (
    SOURCE_DIR, EXPORT_DIR, AGENDA_DAT, PLANC_DAT,
    AGENDA_FIELDS, PATIENTS_FIELDS, ACTES_TEXTES_FIELDS, ACTES_CODES_FIELDS,
)
from extractors.agenda import extract_agenda
from extractors.patients import extract_patients
from extractors.actes import extract_actes
from extractors.dat_analyzer import analyze_dat
from exporters.csv_export import export_csv
from rapport import generer_rapport


def main():
    print("=" * 50)
    print("EXTRACTION PERVASIVE / BTRIEVE")
    print("=" * 50)

    if not os.path.isdir(SOURCE_DIR):
        print(f"\nERREUR : Repertoire source introuvable : {SOURCE_DIR}")
        print("Verifiez que les fichiers sont bien dans ce repertoire.")
        sys.exit(1)

    os.makedirs(EXPORT_DIR, exist_ok=True)

    stats = {
        "nb_agenda": 0,
        "nb_patients": 0,
        "nb_actes_textes": 0,
        "nb_actes_codes": 0,
        "fichiers_traites": [],
        "analyses_dat": [],
        "erreurs": [],
    }

    # --- Extraction agenda ---
    print("\n[1/4] Extraction agenda (AGENDA_*.bak)...")
    try:
        agenda = extract_agenda(SOURCE_DIR)
        if agenda:
            filepath = os.path.join(EXPORT_DIR, "agenda_exploitable.csv")
            stats["nb_agenda"] = export_csv(agenda, filepath, AGENDA_FIELDS)
            stats["fichiers_traites"].append("AGENDA_*.bak")
    except Exception as e:
        msg = f"Erreur extraction agenda : {e}"
        print(f"  ! {msg}")
        stats["erreurs"].append(msg)

    # --- Extraction patients ---
    print("\n[2/4] Extraction patients (LESPAT*.*)...")
    try:
        patients = extract_patients(SOURCE_DIR)
        if patients:
            filepath = os.path.join(EXPORT_DIR, "patients_exploitables.csv")
            stats["nb_patients"] = export_csv(patients, filepath, PATIENTS_FIELDS)
            stats["fichiers_traites"].append("LESPAT*.*")
    except Exception as e:
        msg = f"Erreur extraction patients : {e}"
        print(f"  ! {msg}")
        stats["erreurs"].append(msg)

    # --- Extraction actes ---
    print("\n[3/4] Extraction actes (ACTES_*.bak)...")
    try:
        actes_textes, actes_codes = extract_actes(SOURCE_DIR)
        if actes_textes:
            filepath = os.path.join(EXPORT_DIR, "actes_textes_exploitables.csv")
            stats["nb_actes_textes"] = export_csv(
                actes_textes, filepath, ACTES_TEXTES_FIELDS
            )
        if actes_codes:
            filepath = os.path.join(EXPORT_DIR, "actes_codes_exploitables.csv")
            stats["nb_actes_codes"] = export_csv(
                actes_codes, filepath, ACTES_CODES_FIELDS
            )
        if actes_textes or actes_codes:
            stats["fichiers_traites"].append("ACTES_*.bak")
    except Exception as e:
        msg = f"Erreur extraction actes : {e}"
        print(f"  ! {msg}")
        stats["erreurs"].append(msg)

    # --- Analyse fichiers .DAT ---
    print("\n[4/4] Analyse fichiers .DAT...")
    for nom_dat in [AGENDA_DAT, PLANC_DAT]:
        chemin_dat = os.path.join(SOURCE_DIR, nom_dat)
        if os.path.isfile(chemin_dat):
            print(f"  Analyse de {nom_dat}...")
            analyse = analyze_dat(chemin_dat)
            stats["analyses_dat"].append(analyse)
            stats["fichiers_traites"].append(nom_dat)
            print(f"    {analyse.get('nb_chaines', 0)} chaines lisibles trouvees")
        else:
            print(f"  {nom_dat} non trouve, ignore.")

    # --- Rapport ---
    generer_rapport(stats, EXPORT_DIR)

    # --- Résumé console ---
    print("\n" + "=" * 50)
    print("RESUME")
    print("-" * 30)
    print(f"  Agenda     : {stats['nb_agenda']} RDV")
    print(f"  Patients   : {stats['nb_patients']} patients")
    print(f"  Actes txt  : {stats['nb_actes_textes']} actes")
    print(f"  Actes codes: {stats['nb_actes_codes']} codes")
    if stats["erreurs"]:
        print(f"  Erreurs    : {len(stats['erreurs'])}")
    print(f"\nExports dans : {EXPORT_DIR}")
    print("=" * 50)


if __name__ == "__main__":
    main()
