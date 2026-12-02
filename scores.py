from enum import Enum

class Critere(Enum):
    DENSITE = "densite"
    VALEUR = "valeur"
    POID = "poid"
def qualites(objets: list[dict], critere:Critere):
    scores = []
    for obj in objets :
        poid = obj[0]
        valeur = obj[1]
        if critere == Critere.VALEUR:
            scores.append(valeur)
        elif critere == Critere.POID:
            scores.append(poid)
        elif critere == Critere.DENSITE:
            scores.append(valeur/poid)
    return scores

def normaliser_minmax(scores):
    minimum = min(scores)
    maximum = max(scores)
    if maximum == minimum:
        return [1 for s in scores]
    return [(s - minimum) / (maximum - minimum) for s in scores]