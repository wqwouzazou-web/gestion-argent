
# Gestion d'Argent – Streamlit

Petite application web pour suivre vos **entrées** (revenus) et **dépenses** (commandes), et voir le **reste** dans votre coffre.

## Lancer en local
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Déployer sur Streamlit Cloud
1. Créez un dépôt GitHub avec `app.py` et `requirements.txt` à la racine.
2. Allez sur https://share.streamlit.io et connectez-vous avec GitHub.
3. Cliquez **New app**, choisissez le dépôt, et le fichier `app.py`, puis **Deploy**.

Les données sont stockées dans `transactions.csv` (dans le dossier de l'app).
