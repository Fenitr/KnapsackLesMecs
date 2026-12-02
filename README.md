<!--
  MODÈLE DE COMPTE RENDU — Hackathon « Sac à dos 0–1 » (ISPM, Algorithmique avancée)
  1. Copiez ce fichier à la racine du dépôt de votre GROUPE sous le nom README.md.
  2. Remplacez chaque « … » et complétez chaque tableau.
  3. Ne supprimez aucune section : écrivez « Non traité » si besoin.
  4. Les chiffres doivent provenir de vos fichiers CSV, pas d'une estimation.
  Vous pouvez supprimer ce commentaire.
-->

# Sac à dos 0–1 — compte rendu

**Groupe :** KnapsackLesMecs · **Mention et niveau :** ESIIA 4

| Membre (NOM, prénom) | Compte GitHub |
|---|---|
| ANDRIANJAFIMALA Fenitriniavo Amboara Joël | @Fenitr |
| HERIFIONONANA Nomena Sarobidy  | @Sarobidy011 |
| RAKOTOMALALA Mihaja Niaina | @RMN-projet |
| RAFALIHARISON Manovasoa Adrien| @Manou-62 |
| ANDRINASAINA Sanadanirina | @sandanirina17 |

| | |
|---|---|
| **Dépôt** | https://github.com/KnapsackLesMecs.git |
| **Adresse renseignée dans le [formulaire de rendu](https://docs.google.com/forms/d/e/1FAIpQLSfdw0EA7a1sWar1eDTjVG7BGPA1To9a1hycb2p0MtQXJVK3vQ/viewform)** | Oui / Non |
| **Date du dernier commit** | 02/12/2026 |

Sujet : [github.com/AndryRAB/hackathon-sac-a-dos](https://github.com/AndryRAB/hackathon-sac-a-dos) · ISPM — [www.ispm-edu.com](https://www.ispm-edu.com)

---

## 0. Reproduire nos résultats

| | |
|---|---|
| **Langage et version** | Python 3.14.5 |
| **Bibliothèques utilisées** (et pourquoi) | random : générateur de données, math : calcul, json : lecture des instances, csv : écriture et relecture des mesures, os, sys, pathlib, enum, typing, matplotlib pour le traçage de courbe, pytest : test. |
| **Générateur pseudo-aléatoire** | Générateur de python random.Random  |
| **Graines** | 101 202 303 |
| **Tentatives par graine et par réglage** | 300 |

Commandes pour relancer chaque expérience, depuis la racine du dépôt :

```
pip install -r requirements.txt
python main.py controle
python main.py solveur
python main.py tirage
python main.py qualité_6
python main.py compromis_10
python trace_courbe.py
```

Organisation du dépôt (un mot par fichier ou dossier) :

```
main.py                    point d'entrée : contrôle, solveur, qualite_6, compromis_10, approfondissement
requirements.txt           dépendances à installer
README.md                  ce compte rendu
instances/                 les 10 instances JSON du sujet
src/
  charge_instance.py       charger une instance
  valider.py               validation d'un sac
  liste_candidats.py       lister les candidats
  scores.py                calcul score et normalisation minmax
  tirage.py                probabilités softmax, tirage par cumul, choix
  tentative.py             tentative 
  mesures.py               mesures de taux de de succes
  trace_courbe.py          lit le CSV de compromis_10 et trace la courbe du taux de succès en fonction de T
```

Format de nos fichiers CSV (une ligne par réglage et par graine) : colonnes et sens de chacune.

- qualite_6.csv et compromis_10.csv : instance, politique, critere, T, graine, tentatives, succes.
  politique: uniforme, glouton, softmax ; critere: aucun (uniforme), valeur, densite ;
  T est vide pour l'uniforme, 0 pour le glouton, la température sinon ; tentatives vaut 300 ;
  succes est le nombre de tentatives ayant renvoyé un témoin valide.
- approfondissement.csv : famille, n, pct, cible, politique, T, graine, tentatives, succes.

Le taux d'un réglage = somme des succes / somme des tentatives sur les trois graines (fonction agreger_csv).

---

## 1. Partie 1 — valider et construire une tentative uniforme

### Question 1 — à la main, sur `cours_3` (K = 6, V = 10)

| Décision x | Ensemble | Poids emporté Σ wᵢxᵢ | Valeur emportée Σ vᵢxᵢ | Verdict du validateur (et raison) |
|---|---|---|---|---|
| (1, 1, 0) | {A, B} | 7 | 12 | NON : le poids 7 dépasse la capacité K = 6 (la valeur 12 suffirait) |
| (1, 0, 0) | {A} | 4 | 7 | NON : le poids 4 convient, mais la valeur 7 est inférieure au seuil V = 10 |
| (0, 1, 1) | {B, C} | 6 | 10 | OUI : poids 6 ≤ 6 et valeur 10 ≥ 10 |

**Prédiction** de la probabilité de succès d'une tentative uniforme, avec le raisonnement :

2/3 car pour les trois cas possibles, A bloque le sac, B ou C permet de compléter le sac 

### Questions 2 et 3 — nos choix d'implémentation

- Représentation des objets, d'une décision x et d'un témoin : un objet est une paire (poids, valeur) repérée par son indice de 0 à n − 1 ; une décision x et un témoin sont représentés par la liste des indices des objets pris. Deux objets de mêmes poids et valeur gardent donc des indices distincts.
- Ce que vérifie notre fonction de validation, dans quel ordre : 
(1) chaque indice est compris entre 0 et n − 1 ; 
(2) il n'y a pas de doublon ; 
(3) le poids total est inférieur ou égal à K ; 
(4) la valeur totale est supérieure ou égale à V.
- Comment notre tentative liste les candidats (xⱼ = 0 et wⱼ + Σ wᵢxᵢ ≤ K) et s'arrête : elle part du sac vide, à chaque étape elle teste d'abord la cible (valeur ≥ V : elle renvoie alors le témoin validé), puis liste les objets inutilisés qui tiennent encore ; si cette liste est vide, elle renvoie none ; sinon elle tire un seul objet avec choisir et l'ajoute au sac. Une nouvelle tentative repart toujours du sac vide.

### Premier contrôle

| Instance | Graine | Tentatives | Succès | Taux |
|---|---|---|---|---|
| `cours_3` | 101 | 300 | 196 | 65,3 % |
| `cours_3` | 202 | 300 | 198 | 66,0 % |
| `cours_3` | 303 | 300 | 201 | 67,0 % |
| **Total** | | 900 | 595 | 66,1 % |

Écart entre notre prédiction et notre mesure, et explication :

La prédiction est 2/3 ≈ 66,7 % et la mesure 595/900 ≈ 66,1 % : l'écart est de 0,6 point. Il est dû à la fluctuation d'échantillonnage (900 essais indépendants : l'écart-type d'un taux est d'environ 1,6 point), pas à une erreur de raisonnement.

Notre solveur à budget sur `cours_3` et sur `impossible_3` (budget utilisé, réponse obtenue, témoin éventuel) :

| Instance | Réponse | Témoin | Tentatives utilisées |
|---|---|---|---|
| `cours_3` | `OUI` | [2, 1] (c'est-à-dire {C, B}, poids 6, valeur 10) | 1 |
| `impossible_3` | `INCONNU` | aucun | 100 (budget épuisé) |

**Pourquoi le solveur renvoie-t-il `INCONNU` quand toutes les tentatives échouent ? Que peut-on conclure, et que ne peut-on pas conclure ?**

Le solveur est une recherche aléatoire : un OUI est toujours certain, car le témoin est vérifié par valider. Mais il n'explore qu'une petite partie des sous-ensembles. Si les 100 tentatives échouent, on sait seulement que ces 100 tirages n'ont pas trouvé de témoin : on ne peut pas conclure qu'il n'en existe pas, donc on ne répond pas NON. On peut juste dire qu'il est probable que le taux de succès par tentative soit faible. Pour impossible_3, nous savons par ailleurs qu'aucun témoin n'existe, mais le solveur ne peut pas le démontrer : il répondrait INCONNU même si un témoin existait mais n'avait pas été tiré. Pour conclure NON il faudrait une preuve.

---

## 2. Partie 2 — du score au tirage

### `qualite_6` : prévision AVANT exécution

- Premier choix du glouton par valeur : le gros objet (valeur 19 contre 5) ; conséquence sur le remplissage : le sac pèse 9, il reste 1 de capacité, aucun petit objet (poids 2) ne tient, le sac vaut 19 < 25. Échec à chaque tentative (taux prévu : 0 %).
- Premier choix du glouton par densité : un petit objet (densité 5/2 = 2,5 contre 19/9 ≈ 2,11) ; conséquence sur le remplissage : on prend les cinq petits objets l'un après l'autre (poids 10, valeur 25), cible atteinte. Succès à chaque tentative (taux prévu : 100 %).

### Question 4 — notre tirage pondéré

Comment nous calculons les probabilités, le cumul et le cas où les arrondis empêchent tout dépassement :

- On travaille sur l'ensemble F des objets admissibles (inutilisés et qui tiennent encore).
- T = 0 : on tire uniformément parmi les objets de F dont le score est maximal.
- T > 0 : on calcule m = max des qⱼ sur F, aᵢ = exp((qᵢ − m)/T) puis Pᵢ = aᵢ / Σⱼ aⱼ. Soustraire m évite les débordements de l'exponentielle.
- On tire un seul nombre u dans [0, 1[ par choix (reproductibilité avec la graine), puis on parcourt les candidats en cumulant les probabilités et on renvoie le premier indice dont le cumul dépasse strictement u.
- Si les erreurs d'arrondi empêchent le cumul de jamais dépasser u (cumul final légèrement inférieur à 1), on renvoie le dernier candidat.

### Question 5 — calcul à la main (`cours_3`, densités brutes, T = 0,10)

| Objet | Densité qᵢ | aᵢ | Pᵢ | Cumul |
|---|---|---|---|---|
| A | 7/4 = 1,7500 | exp(0) = 1 | 0,5350 | 0,5350 |
| B | 5/3 ≈ 1,6667 | exp(−0,0833/0,10) ≈ 0,4346 | 0,2325 | 0,7675 |
| C | 5/3 ≈ 1,6667 | exp(−0,0833/0,10) ≈ 0,4346 | 0,2325 | 1,0000 |

Somme des probabilités : 1,0000 · Objet tiré pour u = 0,60 : B

### Question 6 — vérification et mesures

Vérification du tirage pondéré sur une liste fixe (nombre de tirages, fréquences observées et probabilités attendues) :

| Objet | Probabilité attendue | Fréquence observée |
|---|---|---|
| A | 0,5350 | 0,5323 |
| B | 0,2325 | 0,2349 |
| C | 0,2325 | 0,2329 |

Les fréquences observées sont à moins de 0,3 point des probabilités calculées : le tirage pondéré est correct.

Mesures sur `qualite_6` (scores normalisés) :

| Politique | Succès / tentatives | Taux |
|---|---|---|
| Uniforme | 751 / 900 (248 + 258 + 245) | 83,4 % |
| Glouton par valeur | 0 / 900 | 0 % |
| Glouton par densité | 900 / 900 | 100 % |

Les gloutons se sont-ils comportés comme prévu ? Comparaison des deux qualités :

Oui, exactement comme prévu : 0 % pour la valeur, 100 % pour la densité, et l'uniforme à 83,4 % pour une prévision de 83,3 %. La valeur est une mauvaise qualité ici car elle ignore le poids : elle choisit l'objet qui contient la plus grande valeur absolue mais qui bloque presque tout le sac. La densité (valeur par unité de poids) mesure l'intérêt de chaque unité de capacité consommée, ce qui est la bonne quantité quand la capacité est limitée. Comme le glouton n'est aléatoire qu'en cas d'égalité des scores, ses taux ne valent que 0 ou 1 sur cette instance : il réussit toujours ou échoue toujours.

---

## 3. Partie 3 — trouver un réglage et le justifier

Avant de mesurer, sur `compromis_10` : que se passe-t-il si le tirage favorise presque toujours le plus grand score ? Et si les dix objets sont presque équiprobables ?

- Presque toujours le plus grand score : le meilleur score (densité) est celui de A. On le prend, il reste 2 de capacité, plus rien ne tient et le sac vaut 7 < 10 : échec. Le seul témoin est {B, C}, il faut donc éviter A au premier tirage. Le glouton pur (T = 0) échoue donc à coup sûr.
- Dix objets presque équiprobables : il faut tirer B ou C d'abord (2 chances sur 10), puis tirer l'autre parmi les huit candidats restants (l'autre de B/C et les sept D, tous de poids 3), soit 1/8 : 2/10 × 1/8 = 2,5 % de succès. Un D tiré à un moment bloque le sac à une valeur < 10.
- Il faut donc un compromis : assez de préférence pour B/C au premier tirage et pour les écarter de A et des D, mais pas trop pour ne pas retomber sur A.

### Question 7 — mesures (graines 101, 202, 303 ; 300 tentatives par graine)

| Réglage | Succès / tentatives (total des 3 graines) | Taux |
|---|---|---|
| Uniforme | 19 / 900 (9 + 2 + 8) | 2,1 % |
| Glouton par densité (T = 0) | 0 / 900 | 0 % |
| T = 0,05 | 341 / 900 (123 + 107 + 111) | 37,9 % |
| T = 0,15 | 503 / 900 (165 + 175 + 163) | **55,9 %** |
| T = 0,30 | 390 / 900 (120 + 133 + 137) | 43,3 % |
| T = 0,70 | 121 / 900 (31 + 46 + 44) | 13,4 % |
| T = 2 | 42 / 900 (19 + 11 + 12) | 4,7 % |

### Question 8 — courbe et analyse

![Taux de succès en fonction de T](resultats/courbe_temperature.png)

**Meilleur réglage essayé :** T = 0,15, avec 503 succès sur 900 (55,9 %).

**Explication de sa position** (rôle du premier choix, objets encore admissibles au deuxième tirage) :

Le succès exige de tirer B ou C au premier choix, puis l'autre au deuxième : P(succès) = P(1er ∈ {B, C}) × P(2e = l'autre | 1er). Calculons ces deux facteurs avec les formules softmax sur les scores normalisés (calcul exact, non issu des CSV, mais qui reproduit les mesures) :

| T | P(1er ∈ {B,C}) | P(2e correct) | Produit | Mesuré |
|---|---|---|---|---|
| 0,05 | 0,38 | 1,00 | 0,38 | 0,379 |
| 0,15 | 0,57 | 0,99 | 0,57 | 0,559 |
| 0,30 | 0,57 | 0,77 | 0,44 | 0,433 |
| 0,70 | 0,41 | 0,35 | 0,14 | 0,134 |
| 2 | 0,27 | 0,19 | 0,05 | 0,047 |

- T petit : le premier choix va presque toujours à A (score 1 contre 0,941) : A est tiré 62 % du temps à T = 0,05 et c'est une impasse, d'où le taux plafonné à 38 %. Au deuxième tirage, après B, les candidats admissibles sont C (0,941) et les sept D (0) : l'écart de score est grand, C est choisi presque sûrement.
- T grand : le premier choix devient presque uniforme (B ou C seulement 27 % à T = 2), et surtout au deuxième tirage C se retrouve en compétition avec sept D de score 0 : il n'est tiré que 19 % du temps.
- T = 0,15 : T est assez grand pour que B et C (0,941) soient tirés presque aussi souvent que A (1), donc A ne monopolise plus le premier choix, et assez petit pour que le deuxième choix soit dominé par C (écart de 0,941 avec les D). Le maximum du produit se situe donc dans cette zone intermédiaire, autour de 0,15 ; nous n'avons mesuré que cinq températures et ne savons pas si le maximum exact se trouve légèrement ailleurs.

---

## 4. Approfondissement (facultatif)

Tableau ou fichier CSV de référence : approfondissement.csv

1. Deux cibles sur la même instance : le softmax passe de 887/900 (98,6 %) pour 70 % de l'optimum à 119/900 (13,2 %) pour 90 % puis 0/900 pour 100 % ; l'uniforme passe de 350 à 4 puis 0. Plus la cible est proche de l'optimum, moins il y a de sacs gagnants, et le taux chute fortement.
2. Les trois tailles à fraction d'optimum fixée : sur independante, à 70 % le softmax passe de 80,9 % (n = 12) à 98,6 % (n = 24) et 97,6 % (n = 48), tandis que l'uniforme reste entre 39 % et 56 % ; à 90 %, l'uniforme s'effondre (4,9 %, 0,4 %, 0 %) et le softmax décroît (16,3 %, 13,2 %, 3,4 %). Sur correlee, à 70 % tout est à 100 % pour les trois tailles ; à 90 %, le softmax monte de 59,7 % à 100 % puis 99 %, l'uniforme reste entre 53 % et 77 %.
3. Comparaison des deux familles : la famille corrélée est beaucoup plus facile aux cibles de 70 % et 90 %. Nous l'expliquons ainsi: comme valeur = poids + 10, la valeur d'un sac dépend surtout de son poids, donc tout sac bien rempli est presque optimal. Dans la famille indépendante, il faut choisir les objets de forte densité, d'où l'avantage du glouton (900/900 à 70 % et 90 %, et même à 100 % pour n = 12 et 24). À 100 % de l'optimum, le renversement est net : le glouton réussit en indépendante (n = 12 et 24) mais échoue sur toutes les instances corrélées (0/900), où la densité (valeur/poids = 1 + 10/poids) favorise les objets légers alors que l'optimum doit remplir précisément la capacité.
4. Effet de la taille, conclusion : l'effet n'est pas le même selon la famille et la cible. Pour les cibles exigeantes (≥ 90 %) sur independante, l'uniforme s'effondre quand n augmente (4,9 % → 0,4 % → 0 % à 90 %) : le nombre de sous-ensembles croît en 2ⁿ alors que les sacs gagnants deviennent proportionnellement très rares. Sur correlee à 70 % la taille n'a aucun effet. Aucune politique ne trouve de témoin à 100 % pour n = 48. Le glouton par densité est la meilleure politique tant que la cible est ≤ 90 % de l'optimum (sauf à 100 % en corrélé) ; il n'est plus fiable à 100 % de l'optimum, où nous n'avons trouvé aucun témoin sur les grandes instances.
5. Comment interpréter un taux mesuré de 0 % : 0/900 ne prouve pas qu'il n'existe pas de témoin. Ici, comme la cible ≤ optimum, un témoin existe toujours (l'optimum est calculé exactement) ; un 0 % mesure seulement l'incapacité de cette politique avec ce budget à le trouver. Pour le glouton, qui n'est aléatoire que sur les égalités, 0/900 signifie qu'il construit toujours le même sac, sans témoin ; ses résultats ne valent que 0 ou 900 dans notre tableau. Pour l'uniforme ou le softmax, 0/900 signifie seulement que le taux par tentative est probablement très inférieur à 1/900 (on ne l'a pas vu), mais pas qu'il soit nul.

---

## 5. Lien avec l'IA

En deux phrases : quelle partie du tirage serait réutilisable pour choisir le prochain token d'un modèle de langage, et d'où proviendraient alors les scores ?

Le tirage pondéré par softmax avec température (calcul des aᵢ = exp((qᵢ − m)/T), normalisation, puis tirage par cumul d'un u uniforme) est exactement ce qu'on peut réutiliser pour choisir le prochain token d'un modèle de langage : T bas donne un choix quasi glouton, T haut un choix plus varié. Les scores proviendraient alors du modèle lui-même, et non d'une densité valeur/poids calculée à la main.

---

## 6. Conclusion

Quelle stratégie trouve le plus souvent une solution avec un budget fixé, et dans quelles conditions ? Appuyez chaque affirmation sur un chiffre mesuré.

Aucune politique n'est la meilleure partout : le meilleur choix dépend de l'instance et de la cible, et un budget de tentatives fixé favorise celle qui a le plus fort taux de succès par tentative.

- Sur qualite_6, le glouton par densité réussit à 100 % (900/900) contre 83,4 % pour l'uniforme et 0 % pour le glouton par valeur : la qualité utilisée compte plus que la règle de tirage.
- Sur compromis_10, le même glouton par densité tombe à 0 % (0/900) car il tombe toujours dans l'impasse A, alors que le softmax à T = 0,15 atteint 55,9 % (503/900) contre 2,1 % pour l'uniforme : un tirage pondéré avec une température intermédiaire est la bonne stratégie quand le meilleur score mène à une impasse. À T trop faible (0,05 : 37,9 %) ou trop élevée (2 : 4,7 %) on perd cet avantage.
- Avec un taux p par tentative, la probabilité de trouver un témoin en B tentatives est 1 − (1 − p)^B (tentatives indépendantes). Sur compromis_10, avec B = 10 tentatives, l'uniforme (p ≈ 0,021) réussit environ 19 % du temps contre plus de 99,9 % pour T = 0,15 (p ≈ 0,559).
- Sur les grandes instances (approfondissement), le glouton par densité trouve un témoin à 70 % et 90 % de l'optimum dans tous les cas (900/900) mais plus à 100 % pour n = 48 ni en famille corrélée ; l'uniforme s'effondre dès que la cible dépasse 90 % ; aucune stratégie testée ne trouve l'optimum pour n = 48 (0/900 partout). Il faudrait pour cela plus de tentatives ou un autre algorithme.

Limites : trois graines seulement, cinq températures testées, une seule instance (compromis_10) pour la courbe, et le maximum exact en T n'est pas localisé.

---

## 7. Transparence sur l'usage de l'IA

> Les outils d'IA sont **autorisés**, à condition d'être **déclarés ici en totalité**. Un usage non déclaré est sanctionné. Une déclaration honnête n'est jamais pénalisée en elle-même. Chaque membre doit pouvoir expliquer à l'oral tout le code rendu, y compris celui produit avec une IA.

Cochez une case :

- [ ] Aucun membre du groupe n'a utilisé d'outil d'IA pour ce hackathon.
- [x] Un ou plusieurs membres ont utilisé des outils d'IA, détaillés ci-dessous.

### Outils utilisés

| Membre | Outil (nom, version ou modèle) | Usage (comprendre, concevoir, coder, déboguer, rédiger, traduire…) | Parties concernées (fichiers, fonctions, questions) |
|---|---|---|---|
| HERIFIONONANA Nomena Sarobidy  | Claude, Claude Sonnet 5.5 | comprendre et déboguer | fichiers, fonctions, questions |
| RAFALIHARISON Manovasoa Adrien| Claude, Claude Sonnet 5.5 | comprendre et déboguer | fichiers, fonctions, questions |
| ANDRIANJAFIMALA Fenitriniavo Amboara Joël | Claude, Claude Sonnet 5.5 | comprendre et déboguer | fichiers, fonctions, questions |
| RAKOTOMALALA Mihaja Niaina | Claude, Claude Sonnet 5.5 | comprendre, déboguer et rédiger| fichiers, fonctions, questions |
| ANDRINASAINA Sanadanirina | Claude, Claude Sonnet 5.5 | comprendre et déboguer | fichiers, fonctions, questions |

### Principales invites (prompts)

Copiez les invites les plus importantes, telles qu'elles ont été écrites, en indiquant le membre concerné. Ajoutez le lien de partage de la conversation si l'outil le permet.

1. Aide moi à comprendre ce sujet
2. Aide moi à rédiger le README pas à pas

### Ce que nous avons fait des réponses

| Partie | Repris tel quel | Modifié (comment, pourquoi) | Rejeté (pourquoi) |
|---|---|---|---|
| README | Oui et partiellement | Garder l'idée générale | … |

### Comment nous avons vérifié

Tests, calculs à la main, comparaison avec la théorie… Indiquez au moins une erreur ou limite repérée dans une réponse d'IA, ou dites qu'il n'y en a pas eu.

Relance controle, solveur, tirage, qualite_6, compromis_10, approfondissement et la courbe. Les prédictions ont été comparées aux mesures. 

---

## 8. Répartition du travail

| Membre | Contributions principales (parties, fichiers, fonctions) |
|---|---|
| HERIFIONONANA Nomena Sarobidy  | valider.py, charge_instance.py |
| RAFALIHARISON Manovasoa Adrien| tentative.py, liste_candidats.py |
| ANDRIANJAFIMALA Fenitriniavo Amboara Joël | scores.py, tirage.py  |
| RAKOTOMALALA Mihaja Niaina | mesure.py, README.md |
| ANDRINASAINA Sanadanirina |trace_courbe.py, main.py|

---

## 9. Autres aides

Personnes consultées hors du groupe, sites, documentation, livres :

…

---

Nous certifions que ce compte rendu décrit fidèlement le travail du groupe, que la section 7 est complète et que chacun de nous peut expliquer tout le code rendu.

| Membre | Date |
|---|---|
| HERIFIONONANA Nomena Sarobidy  | 02/12/2026 |
| RAFALIHARISON Manovasoa Adrien| 02/12/2026 |
| ANDRIANJAFIMALA Fenitriniavo Amboara Joël | 02/12/2026 |
| RAKOTOMALALA Mihaja Niaina | 02/12/2026 |
| ANDRINASAINA Sanadanirina | 02/12/2026 |
