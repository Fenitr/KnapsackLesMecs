import math

def probabilite(candidats, scores, T):
    maximum = max(scores[j] for j in candidats)
    a = [math.exp((scores[j] - maximum) / T) for j in candidats]
    somme = sum(a)
    return [x / somme for x in a]


def tirer_cumul(candidats, proba, rng):
    u = rng.random()
    cumul = 0.0
    for j, p in zip(candidats, proba):
        cumul += p
        if cumul > u:
            return j
    return candidats[-1]


def choisir(candidats, scores, T, rng):
    if T is None:
        return rng.choice(candidats)
    if T == 0:
        maximum = max(scores[j] for j in candidats)
        meilleurs = [j for j in candidats if math.isclose(scores[j], maximum)]
        return rng.choice(meilleurs)
    probas = probabilite(candidats, scores, T)
    return tirer_cumul(candidats, probas, rng)
