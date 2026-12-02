def liste_candidats(objets, K, sac):
    poids_courant = sum(objets[i][0] for i in sac)
    reste = K-poids_courant
    candidats = []
    for j in range(len(objets)):
        if j not in sac and objets[j][0] <= reste:
            candidats.append(j)
    return candidats