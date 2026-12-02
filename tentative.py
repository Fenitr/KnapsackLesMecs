from liste_candidats import liste_candidats
from tirage import choisir
from valider import valider

def tentative(objets, K, V, scores, T, rng):
    sac = []
    valeur = 0
    while True:
        if valeur >= V:
            if valider(objets, K, V, sac):
                return sac
            return None
        candidats = liste_candidats(objets, K, sac)
        if not candidats:
            return None
        j = choisir(candidats, scores, T, rng)
        sac.append(j)
        valeur += objets[j][1]

def solveur(objets, K, V, scores, T, budget, rng):
    for essai in range(1, budget + 1):
        temoin = tentative(objets, K, V, scores, T, rng)
        if temoin is not None:
            return "OUI", temoin, essai
    return "INCONNU", None, budget