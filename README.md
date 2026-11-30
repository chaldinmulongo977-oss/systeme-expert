# URKIM Santé+ — Système expert d'orientation (TP IA symbolique, L3 LMD)

Outil d'orientation, pas un diagnostic. Règles et seuils = exemples pédagogiques à valider par un professionnel de santé.

## Lancer
    pip install -r requirements.txt
    python tests.py            # 7 scénarios + chaînage arrière
    streamlit run app.py       # interface (http://localhost:8501)

## Fichiers
- moteur.py  : base de faits, base de règles, chaînage avant/arrière, validation, explications
- app.py     : interface Streamlit (Poppins, images, 4 pages)
- tests.py   : scénarios de validation
- resultats_tests.txt : sortie réelle des tests

## Images et police (facultatif, dossier assets/)
- assets/hero.jpg (1600x500), photo1.jpg, photo2.jpg, photo3.jpg (800x600), logo.png
- assets/fonts/Poppins-Regular.ttf, -Medium, -SemiBold, -Bold (police hors ligne)
Sans ces fichiers, des illustrations intégrées sont utilisées.
