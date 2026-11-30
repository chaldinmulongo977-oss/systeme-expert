"""tests.py - Scénarios de validation. Lancer : python tests.py"""
from datetime import date, timedelta

import moteur as M

AUJ = date(2026, 11, 30)
J = lambda n: AUJ - timedelta(days=n)
BASE = {"rapport": "OUI", "date_rapport": J(10), "protection": "OUI", "incident": "AUCUN", "ce": "NON",
        "retard": "NON", "cycle": "OUI", "date_regles": None, "test": "PAS_FAIT", "date_test": None}


def lancer(**kw):
    s = {**BASE, **kw}
    faits, _, _ = M.construire_faits(s, AUJ)
    connus, trace = M.chainage_avant(faits)
    assert not M.valider(s, AUJ)[0] and not M.incoherences(connus)
    return connus, trace


def test(nom, connus, attendus, interdits=()):
    ok = all(a in connus for a in attendus) and not any(i in connus for i in interdits)
    print(("OK   " if ok else "ECHEC"), nom, "->", sorted(c for c in connus if c in M.PRIORITE))
    return ok


r = [
    test("1 Sans incident", lancer()[0], ["aucune_exposition_identifiee"], ["exposition_potentielle"]),
    test("2 Préservatif rompu", lancer(incident="PRESERVATIF")[0], ["incident_contraceptif", "exposition_potentielle"]),
    test("3 Non protégé récent", lancer(protection="NON", date_rapport=J(2))[0], ["orientation_rapide"]),
    test("4 Retard des règles", lancer(retard="OUI")[0], ["test_recommande"]),
    test("5 Test positif", lancer(test="POSITIF", date_test=J(1))[0], ["consultation_medicale"]),
    test("6 Infos insuffisantes", lancer(date_rapport=None, protection="INCONNU", incident="INCONNU")[0],
         ["evaluation_complementaire"], ["aucune_exposition_identifiee", "orientation_rapide"]),
    test("7 Test négatif trop tôt", lancer(test="NEGATIF", date_rapport=J(6), date_test=J(1))[0], ["renouveler_test"]),
]
faits, _, _ = M.construire_faits({**BASE, "protection": "NON", "date_rapport": J(2)}, AUJ)
statut, arbre = M.chainage_arriere("orientation_rapide", faits)
print("\nChaînage arrière :", statut)
print("\n".join(M.arbre_texte(arbre)))
print(f"\n{sum(r)}/{len(r)} scénarios réussis")
