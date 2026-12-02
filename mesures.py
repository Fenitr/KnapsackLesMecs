import csv
import os
import random
from tentative import tentative

def mesure_taux(inst, scores, T, graine, nb_tentatives=300):
    rng = random.Random(graine)
    succes = 0
    for _ in range(nb_tentatives):
        temoin = tentative(inst["objets"], inst["capacite"], inst["cible"], scores, T, rng)
        if temoin is not None:
            succes += 1
    return succes, nb_tentatives

def ecrire_csv(chemin, lignes):
    dossier = os.path.dirname(chemin)
    if dossier != "":
        os.makedirs(dossier, exist_ok=True)
    colonnes = list(lignes[0].keys())
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colonnes)
        w.writeheader()
        w.writerows(lignes)

def agreger_csv(chemin):
    totaux = {}
    with open(chemin, newline="", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            cle = (ligne["politique"], ligne["critere"], ligne["T"])
            if cle not in totaux:
                totaux[cle] = [0, 0]
            totaux[cle][0] += int(ligne["succes"])
            totaux[cle][1] += int(ligne["tentatives"])
    resultats = {}
    for cle in totaux:
        s = totaux[cle][0]
        t = totaux[cle][1]
        resultats[cle] = (s, t, s / t)
    return resultats

def cible_optimum(optimum, pct):
    return -(-pct * optimum // 100)