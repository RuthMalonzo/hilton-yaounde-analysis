@"
# Analyse des Avis Hilton Yaoundé
Scraping et analyse des avis TripAdvisor du Hilton Yaoundé.

## Fichiers
- test_projet.py : scraping TripAdvisor
- app.py : application Streamlit
- hilton_yaounde_reviews.csv : données collectées

## Installation
pip install streamlit pandas matplotlib seaborn selenium langdetect

## Lancer l'application
streamlit run app.py
"@ | Set-Content README.md
git add README.md
git commit -m "Ajout README"
git push
