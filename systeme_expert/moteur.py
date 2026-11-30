"""moteur.py - Système expert d'orientation (risque de grossesse non désirée).
Base de faits, base de règles, chaînage avant/arrière, validation, explication.
100 % local : aucune API, aucune connexion Internet.
ATTENTION : règles et seuils = exemples pédagogiques, à valider par un professionnel de santé."""
import json
from datetime import date

SEUIL_RECENT_JOURS = 5   # rapport "récent" (à valider médicalement)
SEUIL_TEST_JOURS = 14    # test "trop précoce" si fait avant ce délai (à valider)

# ---------------- Base de règles : SI (toutes vraies) ALORS conclusion ----------------
REGLES = [
    {"id": "R1", "si": ["rapport_non_protege"], "alors": "exposition_potentielle"},
    {"id": "R2", "si": ["preservatif_dechire"], "alors": "incident_contraceptif"},
    {"id": "R2b", "si": ["oubli_contraception"], "alors": "incident_contraceptif"},
    {"id": "R3", "si": ["incident_contraceptif"], "alors": "exposition_potentielle"},
    {"id": "R4", "si": ["exposition_potentielle", "rapport_recent"], "alors": "orientation_rapide"},
    {"id": "R5", "si": ["retard_regles"], "alors": "test_recommande"},
    {"id": "R6", "si": ["test_positif"], "alors": "consultation_medicale"},
    {"id": "R7", "si": ["test_negatif", "test_trop_tot"], "alors": "renouveler_test"},
    {"id": "R8", "si": ["exposition_potentielle", "contraception_urgence_utilisee"], "alors": "avis_suivi"},
    {"id": "R9", "si": ["protection_sans_incident"], "alors": "aucune_exposition_identifiee"},
    {"id": "R9b", "si": ["aucun_rapport"], "alors": "aucune_exposition_identifiee"},
    {"id": "R10", "si": ["info_insuffisante"], "alors": "evaluation_complementaire"},
]

LIB = {
    "aucun_rapport": "Aucun rapport sexuel signalé",
    "rapport_non_protege": "Rapport non protégé signalé",
    "preservatif_dechire": "Préservatif déchiré ou glissé",
    "oubli_contraception": "Oubli de contraception",
    "protection_sans_incident": "Protection utilisée sans incident",
    "rapport_recent": "Rapport datant de moins de 5 jours",
    "retard_regles": "Retard des règles signalé",
    "contraception_urgence_utilisee": "Contraception d'urgence déjà utilisée",
    "test_positif": "Test de grossesse positif",
    "test_negatif": "Test de grossesse négatif",
    "test_trop_tot": "Test réalisé trop tôt",
    "info_insuffisante": "Informations clés manquantes",
    "incident_contraceptif": "Incident contraceptif identifié",
    "exposition_potentielle": "Situation d'exposition potentielle",
    "orientation_rapide": "Orientation rapide vers un professionnel de santé ou un pharmacien",
    "test_recommande": "Test de grossesse à réaliser au moment approprié",
    "consultation_medicale": "Consultation médicale nécessaire",
    "renouveler_test": "Test à renouveler",
    "avis_suivi": "Suivi après contraception d'urgence",
    "aucune_exposition_identifiee": "Aucune exposition identifiée",
    "evaluation_complementaire": "Évaluation complémentaire nécessaire",
}

RECOS = {
    "consultation_medicale": "Consultez un médecin ou une sage-femme pour confirmer le résultat et être accompagnée.",
    "orientation_rapide": "Contactez rapidement un pharmacien ou un professionnel de santé pour évaluer les possibilités de contraception d'urgence.",
    "avis_suivi": "Contraception d'urgence déjà utilisée : demandez conseil pour savoir si un suivi est nécessaire.",
    "renouveler_test": "Test négatif possiblement trop précoce : renouvelez-le au moment approprié, selon la notice ou l'avis d'un professionnel.",
    "test_recommande": "Un retard de règles est signalé : faites un test de grossesse au moment approprié.",
    "exposition_potentielle": "Une évaluation par un professionnel de santé est conseillée (mesures adaptées, contraception, dépistage des IST).",
    "evaluation_complementaire": "Informations insuffisantes : complétez le questionnaire ou demandez une évaluation à un professionnel de santé.",
    "aucune_exposition_identifiee": "Aucune exposition identifiée d'après vos réponses. Cela ne garantit pas l'absence de grossesse : en cas de doute, parlez-en à un professionnel.",
}

PRIORITE = ["consultation_medicale", "orientation_rapide", "avis_suivi", "renouveler_test", "test_recommande",
            "exposition_potentielle", "evaluation_complementaire", "aucune_exposition_identifiee"]

SYNTHESES = {
    "consultation_medicale": ("attention", "Consultation médicale recommandée",
        "Un test positif doit être confirmé et suivi par un professionnel de santé. Prenez rendez-vous pour une confirmation et un accompagnement."),
    "orientation_rapide": ("attention", "Demandez conseil dès que possible",
        "Un rapport susceptible d'entraîner une grossesse date de moins de cinq jours. Parlez rapidement à un pharmacien ou à un professionnel de santé pour évaluer les possibilités de contraception d'urgence."),
    "avis_suivi": ("attention", "Un suivi est conseillé",
        "Une contraception d'urgence a déjà été utilisée dans une situation d'exposition. Demandez l'avis d'un professionnel de santé."),
    "renouveler_test": ("info", "Renouvelez le test au bon moment",
        "Le test négatif a peut-être été réalisé trop tôt pour être concluant."),
    "test_recommande": ("info", "Un test de grossesse est conseillé",
        "Un retard de règles est signalé. Un test, fait au moment approprié, permet de vérifier la situation."),
    "exposition_potentielle": ("info", "Exposition potentielle : évaluation conseillée",
        "Votre situation mérite d'être évaluée par un professionnel de santé."),
    "evaluation_complementaire": ("info", "Informations insuffisantes",
        "Le système ne peut pas conclure avec les réponses fournies. Complétez le questionnaire ou consultez un professionnel."),
    "aucune_exposition_identifiee": ("ok", "Aucune exposition identifiée",
        "D'après les réponses fournies, aucune exposition n'est identifiée. Ce résultat ne garantit pas l'absence de grossesse."),
}

SIGNES_ALERTE = ["Douleur abdominale intense", "Malaise ou évanouissement", "Saignements abondants"]


# ---------------- Collecte -> base de faits (True / False / None = inconnu) ----------------
def tri(v):
    return {"OUI": True, "NON": False}.get(v)


def construire_faits(s, aujourdhui=None):
    """Retourne (faits, manquantes, secondaires)."""
    aujourdhui = aujourdhui or date.today()
    rap, prot, inc, test = tri(s["rapport"]), tri(s["protection"]), s["incident"], s["test"]
    jours = (aujourdhui - s["date_rapport"]).days if s.get("date_rapport") and rap is not False else None
    delai_test = (s["date_test"] - s["date_rapport"]).days if s.get("date_test") and s.get("date_rapport") else None
    if rap is False:
        non_prot = False
    elif rap and prot is False:
        non_prot = True
    elif rap and prot:
        non_prot = False
    else:
        non_prot = None

    def incident(code):
        if rap is False or prot is False:
            return False
        return {"AUCUN": False, code: True}.get(inc)

    manquantes = []
    if rap is None:
        manquantes.append("Existence d'un rapport susceptible d'entraîner une grossesse")
    if rap:
        if jours is None:
            manquantes.append("Date du dernier rapport")
        if prot is None:
            manquantes.append("Utilisation d'une protection")
        if prot and inc == "INCONNU":
            manquantes.append("Éventuel incident contraceptif")
    faits = {
        "aucun_rapport": rap is False,
        "rapport_non_protege": non_prot,
        "preservatif_dechire": incident("PRESERVATIF"),
        "oubli_contraception": incident("OUBLI"),
        "protection_sans_incident": bool(rap and prot and inc == "AUCUN"),
        "rapport_recent": None if jours is None else 0 <= jours < SEUIL_RECENT_JOURS,
        "retard_regles": tri(s["retard"]),
        "contraception_urgence_utilisee": tri(s["ce"]),
        "test_positif": test == "POSITIF",
        "test_negatif": test == "NEGATIF",
        "test_trop_tot": (None if delai_test is None else delai_test < SEUIL_TEST_JOURS) if test == "NEGATIF" else False,
        "info_insuffisante": bool(manquantes),
    }
    secondaires = []
    if faits["retard_regles"] is None:
        secondaires.append("Retard des règles")
    if tri(s["cycle"]) is None:
        secondaires.append("Régularité du cycle")
    return faits, manquantes, secondaires


# ---------------- Validation (cohérence des réponses) ----------------
def valider(s, aujourdhui=None):
    aujourdhui = aujourdhui or date.today()
    erreurs, avert = [], []
    for cle, nom in (("date_rapport", "du rapport"), ("date_regles", "des dernières règles"), ("date_test", "du test")):
        if s.get(cle) and s[cle] > aujourdhui:
            erreurs.append(f"La date {nom} est dans le futur.")
    if s.get("date_test") and s.get("date_rapport") and s["date_test"] < s["date_rapport"]:
        erreurs.append("Le test de grossesse est daté avant le rapport : vérifiez les dates.")
    if s["protection"] == "NON" and s["incident"] == "PRESERVATIF":
        erreurs.append("Un préservatif déchiré est incompatible avec « aucune protection utilisée ».")
    if s["rapport"] == "NON" and s.get("date_rapport"):
        avert.append("Une date de rapport est indiquée alors que vous répondez « Non » : elle est ignorée.")
    if s["test"] == "PAS_FAIT" and s.get("date_test"):
        avert.append("Une date de test est indiquée sans test réalisé : elle est ignorée.")
    return erreurs, avert


def incoherences(connus):
    paires = [("aucune_exposition_identifiee", "exposition_potentielle"),
              ("aucune_exposition_identifiee", "orientation_rapide"),
              ("aucune_exposition_identifiee", "evaluation_complementaire"),
              ("test_positif", "test_negatif")]
    return [f"{LIB[a]} / {LIB[b]}" for a, b in paires if a in connus and b in connus]


# ---------------- Chaînage avant ----------------
def chainage_avant(faits, regles=REGLES):
    """Part des faits vrais, applique les règles jusqu'à stabilité. Retourne (connus, trace)."""
    connus = {k for k, v in faits.items() if v is True}
    trace, declenchees, change = [], set(), True
    while change:
        change = False
        for r in regles:
            if r["id"] not in declenchees and all(c in connus for c in r["si"]):
                declenchees.add(r["id"])
                trace.append(r)
                connus.add(r["alors"])
                change = True
    return connus, trace


# ---------------- Chaînage arrière ----------------
def chainage_arriere(but, faits, regles=REGLES, pile=()):
    """Part d'un but, cherche les règles qui le concluent. Retourne (True/False/None, arbre)."""
    if but in faits:
        return faits[but], {"but": but, "statut": faits[but], "regles": []}
    candidates = [r for r in regles if r["alors"] == but]
    if but in pile or not candidates:
        return False, {"but": but, "statut": False, "regles": []}
    noeud, prouve, inconnu = {"but": but, "regles": []}, False, False
    for r in candidates:
        sous = [chainage_arriere(c, faits, regles, pile + (but,)) for c in r["si"]]
        statuts = [x[0] for x in sous]
        sr = True if all(x is True for x in statuts) else (False if any(x is False for x in statuts) else None)
        noeud["regles"].append({"id": r["id"], "statut": sr, "conditions": [x[1] for x in sous]})
        prouve, inconnu = prouve or sr is True, inconnu or sr is None
    noeud["statut"] = True if prouve else (None if inconnu else False)
    return noeud["statut"], noeud


def arbre_texte(n, niveau=0):
    marque = {True: "[VRAI]", False: "[FAUX]", None: "[INCONNU]"}[n["statut"]]
    lignes = ["    " * niveau + f"{LIB.get(n['but'], n['but'])}  {marque}"]
    for r in n["regles"]:
        lignes.append("    " * niveau + f"  via {r['id']} {marque_court(r['statut'])}")
        for c in r["conditions"]:
            lignes += arbre_texte(c, niveau + 2)
    return lignes


def marque_court(s):
    return {True: "(satisfaite)", False: "(non satisfaite)", None: "(indéterminée)"}[s]


# ---------------- Explication et recommandations ----------------
def explication(trace):
    return [{"regle": r["id"], "situation": " + ".join(LIB[c] for c in r["si"]),
             "conclusion": LIB[r["alors"]], "orientation": RECOS.get(r["alors"], "Étape intermédiaire du raisonnement.")}
            for r in trace]


def synthese(connus):
    for code in PRIORITE:
        if code in connus:
            return (code,) + SYNTHESES[code]
    return ("aucune", "info", "Aucune conclusion", "Les informations fournies ne permettent pas de conclure.")


def recommandations(connus):
    codes = [c for c in PRIORITE if c in connus]
    if len(codes) > 1:  # "aucune exposition" ne s'affiche pas à côté d'une autre orientation
        codes = [c for c in codes if c != "aucune_exposition_identifiee"]
    return [RECOS[c] for c in codes]


def enregistrer_resume(connus, trace, chemin="journal_anonyme.json"):
    """Facultatif : seulement règles/conclusions, aucune date ni donnée personnelle."""
    try:
        with open(chemin, encoding="utf-8") as f:
            journal = json.load(f)
    except (OSError, ValueError):
        journal = []
    journal.append({"jour": date.today().isoformat(), "regles": [r["id"] for r in trace],
                    "conclusions": sorted(c for c in connus if c in PRIORITE)})
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(journal, f, ensure_ascii=False, indent=1)
