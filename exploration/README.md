# Exploration DVF

Code d'exploration, distinct de l'application. Les résultats sont résumés dans [docs/exploration-dvf.md](../docs/exploration-dvf.md) et [docs/modele-resultats.md](../docs/modele-resultats.md).

Depuis la racine du projet, avec Python 3.13 :

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r exploration\requirements.txt
.venv\Scripts\python exploration\download_dvf.py
cd exploration
..\.venv\Scripts\python -m pytest
..\.venv\Scripts\python -m nbconvert --to notebook --execute --inplace exploration_dvf.ipynb
..\.venv\Scripts\python -m nbconvert --to notebook --execute --inplace modele.ipynb
```

- `download_dvf.py` : télécharge environ 60 Mo dans `data/raw` et écrit `dvf_manifest.json` (empreintes des fichiers)
- `dvf_cleaning.py` : règles de nettoyage
- `baseline.py` : baseline et mesures d'erreur
- `features.py` : variables du modèle, sans information postérieure à l'estimation
- `models.py` : paramètres des modèles et périodes
- `intervals.py` : calibration de la fourchette
- `final_test.py` : test final, exécuté une seule fois ; résultat dans `test_final.json`

`data/` est exclu de Git : DVF contient des données à caractère personnel. Archiver ce dossier ailleurs, car les fichiers publiés sont remplacés à chaque mise à jour.
