def valider(objets, capacite, cible, indice):
    for i in indice:
        if not isinstance(i, int) or i < 0 or i >= len(objets):
            return False
        if len(set(indice)) != len(indice):
            return False
        poid = sum(objets[i][0] for i in indice)
        valeur = sum(objets[i][1] for i in indice)

        return poid <= capacite and valeur >= cible
