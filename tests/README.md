# Masrouf مصروف

Assistant de budget pour étudiant : on écrit une dépense en une phrase
(« taxi 6 dinars »), l'application extrait le montant, catégorise
automatiquement (TF-IDF + régression logistique), calcule le budget
par jour et prévient en cas de dépassement.

## Lancer en local

    pip install -r requirements.txt
    python -m streamlit run app.py

## Tests

    python -m pytest -v

## Structure

- `app.py` : interface Streamlit
- `budget.py` : calcul du budget et de la prévision
- `parser.py` : extraction du montant et du libellé
- `classifier.py` : catégorisation automatique
- `db.py` : accès SQLite
- `tests/` : tests unitaires pytest

Projet réalisé dans le cadre du TP de génie logiciel, ISI Ariana.