"""Configuration centralisée pour l'extraction Pervasive/Btrieve."""

import os

# Répertoires
SOURCE_DIR = r"C:\temp\L100"
EXPORT_DIR = os.path.join(SOURCE_DIR, "EXPORT")

# Format CSV
CSV_SEPARATOR = ";"
ENCODING = "utf-8"

# Fichier maître patients
LESPAT_FILENAME = "LESPAT.DAT"

# Extensions à scanner (toutes les bases potentielles)
EXTENSIONS_SCAN = (".dat", ".DAT", ".bak", ".BAK")

# Longueur minimale d'une chaîne lisible extraite
MIN_STRING_LENGTH = 3

# Champs du fichier maître patients (colonnes fixes)
PATIENTS_BASE_FIELDS = ["patient_id", "nom", "prenom", "code_a", "code_b", "code_c"]
