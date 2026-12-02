import sys
import random
from src.charge_instance import charge_instance
from src.scores import Critere, qualites, normaliser_minmax
from src.tirage import probabilite, tirer_cumul
from src.tentative import solveur
from src.mesures import mesure_taux, ecrire_csv, agreger_csv, cible_optimum

GRAINES = [101, 202, 303]

def executer_reglages(inst, reglages, chemin_csv):
    lignes = []
    for politique, critere, T in reglages:
        scores = normaliser_minmax(qualites(inst["objets"], critere))
        for graine in GRAINES:
            succes, tentatives = mesure_taux(inst, scores, T, graine)
            if T is None:
                T_ecrit = ""
            else:
                T_ecrit = T
            if politique == "uniforme":
                critere_ecrit = "aucun"
            else:
                critere_ecrit = critere.value
            lignes.append({"instance": inst["nom"], "politique": politique,
                           "critere": critere_ecrit, "T": T_ecrit,
                           "graine": graine, "tentatives": tentatives,
                           "succes": succes})
    ecrire_csv(chemin_csv, lignes)
    resultats = agreger_csv(chemin_csv)
    for cle in resultats:
        s, t, taux = resultats[cle]
        print(cle, s, "/", t, "=", round(taux, 3))

def lancer_controle():
    inst = charge_instance("instances/cours_3.json")
    scores = qualites(inst["objets"], Critere.DENSITE)
    total_succes = 0
    total_tentatives = 0
    for graine in GRAINES:
        succes, tentatives = mesure_taux(inst, scores, None, graine)
        print("graine", graine, ":", succes, "/", tentatives)
        total_succes += succes
        total_tentatives += tentatives
    print("total :", total_succes, "/", total_tentatives, "=", round(total_succes / total_tentatives, 3))

def lancer_solveur():
    budget = 100
    for nom in ["cours_3", "impossible_3"]:
        inst = charge_instance("instances/" + nom + ".json")
        scores = qualites(inst["objets"], Critere.DENSITE)
        rng = random.Random(101)
        reponse, temoin, utilise = solveur(inst["objets"], inst["capacite"], inst["cible"], scores, None, budget, rng)
        print(nom, ":", reponse, "| témoin :", temoin, "| tentatives utilisées :", utilise)

def lancer_verification_tirage():
    inst = charge_instance("instances/cours_3.json")
    scores = qualites(inst["objets"], Critere.DENSITE)
    candidats = [0, 1, 2]
    probas = probabilite(candidats, scores, 0.10)
    print("probabilités attendues :", [round(p, 4) for p in probas], "somme =", round(sum(probas), 4))
    rng = random.Random(101)
    nb_tirages = 100000
    comptes = [0, 0, 0]
    for _ in range(nb_tirages):
        j = tirer_cumul(candidats, probas, rng)
        comptes[j] += 1
    print("fréquences observées :", [round(c / nb_tirages, 4) for c in comptes])

def lancer_qualite_6():
    inst = charge_instance("instances/qualite_6.json")
    reglages = [("uniforme", Critere.DENSITE, None),
                ("glouton", Critere.VALEUR, 0),
                ("glouton", Critere.DENSITE, 0)]
    executer_reglages(inst, reglages, "resultats/qualite_6.csv")

def lancer_compromis_10():
    inst = charge_instance("instances/compromis_10.json")
    reglages = [("uniforme", Critere.DENSITE, None),
                ("glouton", Critere.DENSITE, 0)]
    for T in [0.05, 0.15, 0.30, 0.70, 2]:
        reglages.append(("softmax", Critere.DENSITE, T))
    executer_reglages(inst, reglages, "resultats/compromis_10.csv")

def lancer_approfondissement():
    reglages = [("uniforme", Critere.DENSITE, None),
                ("glouton", Critere.DENSITE, 0),
                ("softmax", Critere.DENSITE, 0.15)]
    lignes = []
    for famille in ["independante", "correlee"]:
        for n in [12, 24, 48]:
            inst = charge_instance("instances/" + famille + "_" + str(n) + ".json")
            for pct in [70, 90, 100]:
                inst["cible"] = cible_optimum(inst["optimum"], pct)
                for politique, critere, T in reglages:
                    scores = normaliser_minmax(qualites(inst["objets"], critere))
                    total_succes = 0
                    total_tentatives = 0
                    for graine in GRAINES:
                        succes, tentatives = mesure_taux(inst, scores, T, graine)
                        if T is None:
                            T_ecrit = ""
                        else:
                            T_ecrit = T
                        lignes.append({"famille": famille, "n": n, "pct": pct,
                                       "cible": inst["cible"], "politique": politique,
                                       "T": T_ecrit, "graine": graine,
                                       "tentatives": tentatives, "succes": succes})
                        total_succes += succes
                        total_tentatives += tentatives
                    print(famille, n, pct, politique, total_succes, "/", total_tentatives)
    ecrire_csv("resultats/approfondissement.csv", lignes)

def main():
    if len(sys.argv) != 2:
        print("Usage : python experiences.py "
              "[controle|solveur|tirage|qualite_6|compromis_10|approfondissement]")
        return
    commande = sys.argv[1]
    if commande == "controle":
        lancer_controle()
    elif commande == "solveur":
        lancer_solveur()
    elif commande == "tirage":
        lancer_verification_tirage()
    elif commande == "qualite_6":
        lancer_qualite_6()
    elif commande == "compromis_10":
        lancer_compromis_10()
    elif commande == "approfondissement":
        lancer_approfondissement()
    else:
        print("Commande inconnue :", commande)

if __name__ == "__main__":
    main()