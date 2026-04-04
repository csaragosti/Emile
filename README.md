# Emile — Extraction Pervasive / Btrieve

Scripts Python pour extraire et exporter les donnees d'une base Pervasive/Btrieve (logiciel medical).

## Donnees cibles

- **Agenda** : rendez-vous (depuis `AGENDA_*.bak`)
- **Patients** : fichier patients (depuis `LESPAT*.*`)
- **Actes** : codes et textes d'actes (depuis `ACTES_*.bak`)
- **Analyse .DAT** : inspection de `AGENDA32.DAT` et `1PLANC.DAT`

## Prerequis

- Python 3.7+
- Aucune dependance externe (stdlib uniquement)
- Fichiers source dans `C:\temp\L100`

## Utilisation

```
python main.py
```

Les exports CSV sont generes dans `C:\temp\L100\EXPORT` :

| Fichier | Contenu |
|---------|---------|
| `agenda_exploitable.csv` | Rendez-vous |
| `patients_exploitables.csv` | Patients |
| `actes_textes_exploitables.csv` | Actes avec description |
| `actes_codes_exploitables.csv` | Codes actes avec references |
| `rapport_extraction.txt` | Rapport global |

## Structure du projet

```
config.py                  Configuration (chemins, patterns)
main.py                    Point d'entree
rapport.py                 Generation du rapport
extractors/
    agenda.py              Extraction agenda (.bak)
    patients.py            Extraction patients (LESPAT)
    actes.py               Extraction actes (.bak)
    dat_analyzer.py        Analyse fichiers .DAT
exporters/
    csv_export.py          Export CSV unifie
```

## Format CSV

- Separateur : `;`
- Encodage : UTF-8
- Compatible Excel
