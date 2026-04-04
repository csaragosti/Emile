# Emile — Extraction Pervasive / Btrieve

Scripts Python pour extraire et croiser les donnees d'une base Pervasive/Btrieve (logiciel medical).

## Principe

1. **LESPAT.DAT** est le fichier maitre : il contient tous les patients avec leur `patient_id`
2. **Tous les autres fichiers** (.DAT, .bak) sont scannes automatiquement
3. Chaque fichier est exporte dans un **CSV individuel**
4. Un **index maitre** (`index_maitre.csv`) croise patients et fichiers :
   - 1 ligne par patient
   - 1 colonne par fichier source ou le patient apparait
   - Le nom du fichier est note dans la cellule

Cela permet de reconstruire les donnees patient par patient en allant chercher dans les CSV individuels.

## Prerequis

- Python 3.7+
- Aucune dependance externe (stdlib uniquement)
- Fichiers source dans `C:\temp\L100`

## Utilisation

```
python main.py
```

## Fichiers generes dans `C:\temp\L100\EXPORT`

| Fichier | Contenu |
|---------|---------|
| `patients_maitre.csv` | Patients extraits de LESPAT.DAT |
| `index_maitre.csv` | Index croise patients x fichiers sources |
| `<NOM_FICHIER>.csv` | Export individuel de chaque fichier source |
| `rapport_extraction.txt` | Rapport global |

## Structure du projet

```
config.py                     Configuration (chemins, constantes)
main.py                       Point d'entree
rapport.py                    Generation du rapport
extractors/
    patients.py               Extraction fichier maitre LESPAT.DAT
    scanner.py                Scanner universel (tous fichiers)
    index_maitre.py           Generation de l'index croise
    agenda.py                 Extraction agenda (.bak)
    actes.py                  Extraction actes (.bak)
    dat_analyzer.py           Analyse fichiers .DAT
exporters/
    csv_export.py             Export CSV unifie
```

## Format CSV

- Separateur : `;`
- Encodage : UTF-8
- Compatible Excel
