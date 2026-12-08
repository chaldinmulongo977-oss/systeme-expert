"""app.py - Interface Streamlit du système expert URKIM Santé+.
Lancer : streamlit run app.py
Images : illustrations SVG intégrées. Pour utiliser vos propres photos, déposez
assets/hero.jpg (bannière) et assets/logo.png (logo) : elles remplacent les SVG."""
import base64
import os
from datetime import date

import streamlit as st

import moteur as M

st.set_page_config(page_title="URKIM Santé+ - Système expert", page_icon="🛡️", layout="wide")

# ---------------- Images intégrées ----------------
SVG_HERO = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#312E81"/><stop offset="1" stop-color="#6D28D9"/></linearGradient></defs><rect width="1200" height="320" fill="url(#g)"/><circle cx="1010" cy="70" r="180" fill="#fff" opacity=".07"/><circle cx="820" cy="320" r="120" fill="#fff" opacity=".06"/><circle cx="880" cy="140" r="32" fill="#8D5524"/><path d="M826 290c0-56 22-96 54-96s54 40 54 96z" fill="#F9A8D4"/><circle cx="985" cy="130" r="32" fill="#C68642"/><path d="M931 290c0-56 22-96 54-96s54 40 54 96z" fill="#A5B4FC"/><path d="M932 80c-13-20-42-7-33 15 7 15 33 31 33 31s26-16 33-31c9-22-20-35-33-15z" fill="#F472B6"/><path d="M1130 56l52 20v44c0 42-26 66-52 78-26-12-52-36-52-78V76z" fill="#fff" opacity=".18"/><path d="M1106 130l17 17 32-36" stroke="#fff" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
SVG_LOGO = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="18" fill="#6D28D9"/><path d="M32 48s-14-9-14-19a8 8 0 0 1 14-5 8 8 0 0 1 14 5c0 10-14 19-14 19z" fill="#fff"/></svg>"""
SVG_ATTENTE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 220"><rect width="400" height="220" rx="20" fill="#EEF0FF"/><rect x="120" y="40" width="160" height="140" rx="16" fill="#fff" stroke="#C3C8F5" stroke-width="3"/><path d="M150 82h100M150 108h100M150 134h60" stroke="#A5B4FC" stroke-width="8" stroke-linecap="round"/><circle cx="268" cy="150" r="26" fill="#3730A3"/><path d="M256 150l9 9 16-18" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
ICONES = {"ok": ("#0F766E", "M13 23l6 6 12-13"), "info": ("#3730A3", "M22 20v12M22 13v.5"),
          "attention": ("#B45309", "M22 12v13M22 31v.5")}


def uri(nom, svg):
    """Image fichier (assets/) si elle existe, sinon SVG intégré. Retourne une data-URI."""
    for ext, mime in (("jpg", "image/jpeg"), ("png", "image/png")):
        chemin = f"assets/{nom}.{ext}"
        if os.path.exists(chemin):
            with open(chemin, "rb") as f:
                return f"data:{mime};base64," + base64.b64encode(f.read()).decode()
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def svg_photo(c1, c2):
    """Illustration de secours si la photo assets/photoN.jpg est absente."""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="800" height="600" fill="url(#g)"/><circle cx="600" cy="150" r="170" fill="#fff" opacity=".1"/><circle cx="200" cy="520" r="140" fill="#fff" opacity=".08"/></svg>'


def photo(nom, titre, texte, c1, c2):
    return f'<div class="photo" style="background-image:url({uri(nom, svg_photo(c1, c2))})"><div><b>{titre}</b><br>{texte}</div></div>'


def police_locale():
    """Poppins hors ligne : déposez assets/fonts/Poppins-Regular.ttf, -Medium, -SemiBold, -Bold."""
    regles = ""
    for poids, nom in ((400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")):
        chemin = f"assets/fonts/Poppins-{nom}.ttf"
        if os.path.exists(chemin):
            with open(chemin, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            regles += f"@font-face{{font-family:'Poppins';font-weight:{poids};src:url(data:font/ttf;base64,{b64}) format('truetype')}}"
    return regles


def icone(cle):
    c, p = ICONES[cle]
    return f'<svg width="44" height="44" viewBox="0 0 44 44"><circle cx="22" cy="22" r="22" fill="{c}"/><path d="{p}" stroke="#fff" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'


CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
__FONTFACE__
html,body,.stApp,.stMarkdown,p,h1,h2,h3,h4,label,button,input,textarea,li,td,th{font-family:'Poppins',system-ui,sans-serif !important}
h1,h2,h3{font-weight:700 !important;letter-spacing:-.01em}
#MainMenu,footer,header{visibility:hidden}
html,body,.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"],[data-testid="stMainBlockContainer"]{background:#FFFFFF !important;color:#1B1F3B}
[data-testid="stMain"] :is(p,label,li,span,td,th,h1,h2,h3,h4,small,div[data-testid="stCaptionContainer"]){color:#000 !important}
[data-testid="stMain"] .hero :is(h1,p){color:#fff !important}
[data-testid="stMain"] .photo,[data-testid="stMain"] .photo *{color:#fff !important}
[data-testid="stMain"] .rid{color:#fff !important}
div[data-testid="stFormSubmitButton"] button *{color:#fff !important}
.block-container{max-width:1250px;padding-top:1.5rem}
section[data-testid="stSidebar"]{background:#1E1B4B}
section[data-testid="stSidebar"] *{color:#E0E7FF !important}
.hero{background:linear-gradient(90deg,rgba(30,27,75,.92),rgba(30,27,75,.35)),url(__HERO__) center/cover;border-radius:22px;padding:64px 48px;min-height:300px;color:#fff;margin-bottom:24px;box-shadow:0 18px 40px rgba(55,48,163,.25)}
.hero h1{color:#fff;font-size:34px;margin:0 0 8px}.hero p{max-width:560px;font-size:17px;line-height:1.55;margin:0;color:#E0E7FF}
.card{background:#fff;border:1px solid #E3E5F0;border-radius:18px;padding:20px 22px;margin-bottom:14px;box-shadow:0 6px 18px rgba(30,27,75,.06)}
.photo{height:260px;border-radius:20px;background-size:cover;background-position:center;position:relative;overflow:hidden;box-shadow:0 12px 28px rgba(30,27,75,.18);display:flex;align-items:flex-end;transition:transform .2s}
.photo:hover{transform:translateY(-4px)}
.photo div{width:100%;padding:60px 20px 18px;color:#fff;font-size:14px;line-height:1.5;background:linear-gradient(0deg,rgba(20,18,60,.92),rgba(20,18,60,0))}
.photo b{font-size:18px}
.card h4{margin:0 0 6px;color:#1B1F3B}.card p{margin:0;color:#5B6078;font-size:15px;line-height:1.5}
.step{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#3730A3;margin:10px 0 4px}
.stat{display:flex;gap:16px;align-items:flex-start;border-radius:16px;padding:20px;margin-bottom:14px;border:1px solid}
.stat h3{margin:0 0 6px;font-size:21px}.stat p{margin:0;line-height:1.55;font-size:15px}
.ok{background:#E8F7F1;border-color:#9AD9BF;color:#0B4F3F}.info{background:#EEF0FF;border-color:#C3C8F5;color:#27307A}
.attention{background:#FFF4DB;border-color:#F2D58A;color:#4A2C00}
.miss{background:#F4F5FA;border-radius:12px;padding:12px 16px;font-size:14px;line-height:1.5;color:#27307A;margin-bottom:12px}
.alerte{background:#FDECEC;border:1px solid #F3B8B8;border-radius:14px;padding:16px 20px;color:#7F1D1D;font-size:14px;line-height:1.6;margin:14px 0}
.rid{background:#3730A3;color:#fff;font-weight:700;font-size:12px;border-radius:8px;padding:3px 9px;margin-right:6px}
.etape{border-left:4px solid #3730A3;background:#fff;border-radius:0 12px 12px 0;padding:12px 16px;margin-bottom:10px;font-size:14px;line-height:1.6}
.legal{color:#5B6078;font-size:13px;line-height:1.6;margin-top:18px}
div[data-testid="stFormSubmitButton"] button{background:#3730A3;color:#fff;border:0;border-radius:12px;min-height:52px;font-weight:600;width:100%}
</style>""".replace("__HERO__", uri("hero", SVG_HERO)).replace("__FONTFACE__", police_locale())
st.markdown(CSS, unsafe_allow_html=True)

LEGAL = '<p class="legal">Outil d\'orientation : il ne remplace pas un avis médical, ne confirme aucune grossesse et ne calcule aucune probabilité. Les règles doivent être validées par un professionnel de santé. Analyse locale, sans Internet ni IA générative.</p>'
ALERTE = '<div class="alerte"><b>Consultez en urgence en cas de :</b> ' + ", ".join(s.lower() for s in M.SIGNES_ALERTE) + ".</div>"
BUTS = {"orientation_rapide": "Une orientation rapide vers un professionnel de santé est-elle nécessaire ?",
        "test_recommande": "Un test de grossesse est-il recommandé ?",
        "consultation_medicale": "Une consultation médicale est-elle nécessaire ?",
        "exposition_potentielle": "Y a-t-il une situation d'exposition potentielle ?"}
OUI_NON = ["Oui", "Non", "Inconnu"]
CODE = {"Oui": "OUI", "Non": "NON", "Inconnu": "INCONNU"}
INCIDENTS = {"Aucun": "AUCUN", "Préservatif déchiré ou glissé": "PRESERVATIF", "Oubli de contraception": "OUBLI", "Inconnu": "INCONNU"}
TESTS = {"Pas fait": "PAS_FAIT", "Négatif": "NEGATIF", "Positif": "POSITIF"}

# ---------------- Navigation ----------------
with st.sidebar:
    st.markdown(f'<img src="{uri("logo", SVG_LOGO)}" width="64" style="border-radius:16px"><h2 style="margin:8px 0 0">URKIM Santé+</h2><p>Informer · Conseiller · Protéger</p>', unsafe_allow_html=True)
    page = st.radio("Navigation", ["Accueil", "Évaluation", "Conseils", "À propos"], label_visibility="collapsed")
    st.markdown("<p style='font-size:13px'>Votre santé, notre priorité.</p>", unsafe_allow_html=True)


def carte(titre, texte):
    st.markdown(f'<div class="card"><h4>{titre}</h4><p>{texte}</p></div>', unsafe_allow_html=True)


def page_accueil():
    st.markdown('<div class="hero"><h1>Protégez-vous, décidez en confiance</h1><p>Un système expert qui vous oriente après un rapport à risque, vous explique chaque étape de son raisonnement et vous renvoie vers un professionnel quand il le faut.</p></div>', unsafe_allow_html=True)
    c = st.columns(3)
    with c[0]:
        st.markdown(photo("photo1", "Prévention", "Le préservatif reste le meilleur moyen de se protéger des grossesses non désirées et des IST.", "#4338CA", "#DB2777"), unsafe_allow_html=True)
    with c[1]:
        st.markdown(photo("photo2", "Planification familiale", "Un professionnel de santé vous aide à choisir la méthode adaptée à votre situation.", "#6D28D9", "#0EA5E9"), unsafe_allow_html=True)
    with c[2]:
        st.markdown(photo("photo3", "Santé reproductive", "Posez vos questions sans jugement. Vos réponses ne sont pas conservées.", "#BE185D", "#6D28D9"), unsafe_allow_html=True)
    st.markdown(LEGAL, unsafe_allow_html=True)


def afficher_resultat(s):
    erreurs, avert = M.valider(s)
    for e in erreurs:
        st.error(e)
    for a in avert:
        st.warning(a)
    if erreurs:
        return
    faits, manquantes, secondaires = M.construire_faits(s)
    connus, trace = M.chainage_avant(faits)
    if M.incoherences(connus):
        st.error("Contradiction logique détectée : " + " ; ".join(M.incoherences(connus)) + ". Vérifiez vos réponses.")
        return
    _, cle, titre, texte = M.synthese(connus)
    st.markdown(f'<div class="stat {cle}">{icone(cle)}<div><h3>{titre}</h3><p>{texte}</p></div></div>', unsafe_allow_html=True)
    if manquantes or secondaires:
        st.markdown('<div class="miss"><b>Informations non renseignées :</b> ' + ", ".join(manquantes + secondaires) + ". Le système ne tire aucune conclusion sur ces points.</div>", unsafe_allow_html=True)
    st.markdown("**Recommandations**")
    for r in M.recommandations(connus):
        st.markdown(f"- {r}")
    st.markdown(ALERTE, unsafe_allow_html=True)
    t1, t2, t3 = st.tabs(["Pourquoi ce résultat ?", "Chaînage arrière", "Faits et règles"])
    with t1:
        st.caption("Chaînage avant : des faits saisis vers les conclusions.")
        for e in M.explication(trace):
            st.markdown(f'<div class="etape"><span class="rid">{e["regle"]}</span><b>Situation :</b> {e["situation"]}<br><b>Conclusion :</b> {e["conclusion"]}<br><b>Orientation :</b> {e["orientation"]}</div>', unsafe_allow_html=True)
        if not trace:
            st.info("Aucune règle n'a été déclenchée.")
    with t2:
        but = st.selectbox("Objectif à vérifier", list(BUTS), format_func=BUTS.get)
        statut, arbre = M.chainage_arriere(but, faits)
        st.markdown({True: "**Objectif prouvé.**", False: "**Objectif non prouvé.**", None: "**Indéterminé : informations manquantes.**"}[statut])
        st.code("\n".join(M.arbre_texte(arbre)), language=None)
    with t3:
        st.table([{"Fait": M.LIB[k], "Valeur": {True: "Oui", False: "Non", None: "Inconnu"}[v]} for k, v in faits.items()])
        st.write("Règles déclenchées : " + (", ".join(r["id"] for r in trace) or "aucune"))
    if s["enregistrer"]:
        M.enregistrer_resume(connus, trace)
        st.caption("Résumé anonyme enregistré (règles et conclusions uniquement).")
    st.markdown(LEGAL, unsafe_allow_html=True)


def page_evaluation():
    st.title("Évaluation de votre situation")
    gauche, droite = st.columns([1, 1.1], gap="large")
    with gauche:
        with st.form("questionnaire"):
            st.markdown('<p class="step">1 · Rapport sexuel</p>', unsafe_allow_html=True)
            rapport = st.radio("Rapport susceptible d'entraîner une grossesse ?", OUI_NON, index=2, horizontal=True)
            d_rapport = st.date_input("Date du dernier rapport (vide si inconnue)", value=None, max_value=date.today(), format="DD/MM/YYYY")
            st.markdown('<p class="step">2 · Protection</p>', unsafe_allow_html=True)
            protection = st.radio("Une protection a-t-elle été utilisée ? (préservatif, pilule…)", OUI_NON, index=2, horizontal=True)
            incident = st.radio("Incident contraceptif ?", list(INCIDENTS), index=3, horizontal=True)
            ce = st.radio("Contraception d'urgence déjà prise ?", OUI_NON, index=2, horizontal=True)
            st.markdown('<p class="step">3 · Cycle et test</p>', unsafe_allow_html=True)
            retard = st.radio("Règles en retard ?", OUI_NON, index=2, horizontal=True)
            cycle = st.radio("Cycle régulier ?", OUI_NON, index=2, horizontal=True)
            d_regles = st.date_input("Date des dernières règles (vide si inconnue)", value=None, max_value=date.today(), format="DD/MM/YYYY")
            test = st.radio("Test de grossesse", list(TESTS), horizontal=True)
            d_test = st.date_input("Date du test (si réalisé)", value=None, max_value=date.today(), format="DD/MM/YYYY")
            enregistrer = st.checkbox("Enregistrer un résumé anonyme (règles uniquement, sans dates)")
            envoye = st.form_submit_button("Analyser la situation")
        st.caption("Analyse faite sur cet appareil. Vos réponses ne sont pas conservées.")
    if envoye:
        st.session_state["saisie"] = {
            "rapport": CODE[rapport], "date_rapport": d_rapport, "protection": CODE[protection],
            "incident": INCIDENTS[incident], "ce": CODE[ce], "retard": CODE[retard], "cycle": CODE[cycle],
            "date_regles": d_regles, "test": TESTS[test], "date_test": d_test, "enregistrer": enregistrer}
    with droite:
        if "saisie" in st.session_state:
            afficher_resultat(st.session_state["saisie"])
        else:
            st.markdown(f'<img src="{uri("attente", SVG_ATTENTE)}" style="width:100%;border-radius:16px">', unsafe_allow_html=True)
            carte("Résultat de l'analyse", "Répondez au questionnaire puis cliquez sur « Analyser la situation ». « Inconnu » est une réponse valable : le système ne devine pas.")


def page_conseils():
    st.title("Conseils")
    c = st.columns(2)
    with c[0]:
        carte("Après un rapport non protégé", "Parlez-en vite à un pharmacien ou à un professionnel de santé : la contraception d'urgence est d'autant plus utile qu'elle est prise tôt.")
        carte("Retard de règles", "Un test de grossesse, fait au moment approprié selon sa notice, permet de vérifier la situation.")
    with c[1]:
        carte("Prévention", "Utilisez un préservatif à chaque rapport : il protège aussi des IST. Parlez de contraception avec un professionnel de santé.")
        carte("Signes d'alerte", "Douleur abdominale intense, malaise ou saignements abondants : consultez en urgence.")
    st.markdown(LEGAL, unsafe_allow_html=True)


def page_apropos():
    st.title("À propos")
    st.write("Projet d'Intelligence Artificielle symbolique (L3 Informatique, Université Révérend Kim). Architecture : interface → base de faits → base de règles → moteur d'inférence → explication → recommandations → validation.")
    st.subheader("Base de règles")
    st.table([{"Règle": r["id"], "SI": " ET ".join(M.LIB[c] for c in r["si"]), "ALORS": M.LIB[r["alors"]]} for r in M.REGLES])
    st.subheader("Chaînage avant et chaînage arrière")
    st.table([{"": "Point de départ", "Chaînage avant": "Les faits saisis", "Chaînage arrière": "Un objectif à prouver"},
              {"": "Sens", "Chaînage avant": "Faits → conclusions", "Chaînage arrière": "But → règles → faits"},
              {"": "Usage ici", "Chaînage avant": "Analyse complète de la situation", "Chaînage arrière": "Vérifier une question précise"},
              {"": "Inconnu", "Chaînage avant": "Règle non déclenchée", "Chaînage arrière": "But déclaré indéterminé"}])
    st.markdown(LEGAL, unsafe_allow_html=True)


{"Accueil": page_accueil, "Évaluation": page_evaluation, "Conseils": page_conseils, "À propos": page_apropos}[page]()
