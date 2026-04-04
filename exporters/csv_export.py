"""Export de données vers des fichiers CSV."""

import csv
import os

from config import CSV_SEPARATOR, ENCODING


def export_csv(data, filepath, fieldnames):
    """Exporte une liste de dictionnaires vers un fichier CSV.

    Args:
        data: Liste de dictionnaires contenant les données.
        filepath: Chemin complet du fichier CSV de sortie.
        fieldnames: Liste ordonnée des noms de colonnes.
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, "w", newline="", encoding=ENCODING) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames,
            delimiter=CSV_SEPARATOR,
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(data)

    print(f"  -> {len(data)} lignes exportees dans {filepath}")
    return len(data)
