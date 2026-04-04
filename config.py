"""Configuration centralisée pour l'extraction Pervasive/Btrieve."""

import os

# Répertoires
SOURCE_DIR = r"C:\temp\L100"
EXPORT_DIR = os.path.join(SOURCE_DIR, "EXPORT")

# Format CSV
CSV_SEPARATOR = ";"
ENCODING = "utf-8"

# Patterns de fichiers
AGENDA_BAK_PATTERN = "AGENDA_*.bak"
PATIENTS_PATTERN = "LESPAT*.*"
ACTES_BAK_PATTERN = "ACTES_*.bak"
AGENDA_DAT = "AGENDA32.DAT"
PLANC_DAT = "1PLANC.DAT"

# Champs agenda
AGENDA_FIELDS = [
    "date_rdv", "heure_rdv", "patient_id", "praticien_id",
    "duree_minutes", "index_rdv", "ft", "operation_metier",
    "operation_technique", "memo", "source_fichier",
]

# Champs patients
PATIENTS_FIELDS = [
    "patient_id", "nom", "prenom", "code_a", "code_b", "code_c",
    "occurrences_extraction", "source_fichier",
]

# Champs actes
ACTES_TEXTES_FIELDS = ["code_acte", "texte_acte", "reference_patient"]
ACTES_CODES_FIELDS = ["code_acte", "reference"]
