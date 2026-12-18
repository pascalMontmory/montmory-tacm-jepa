# JEPA · vérifier la réponse à une intervention

Une cible mesurable pour un contrôleur conditionné par une consigne est la réponse
à deux consignes contraires depuis le même état initial, sur le même axe physique
défini avant le test. On exige une projection au moins τ dans le sens demandé
pour les deux commandes, τ>0. Deux déplacements opposés peuvent tous deux
être erronés. Si le décodeur déterministe reçoit exactement le même argument
pour les deux commandes, au moins une échoue. Cette conclusion requiert que
toutes ses entrées soient identiques, y compris les entrées auxiliaires.

## Objet prouvé

Dans Audit.lean, miss est une somme récursive des masses des chemins sans échec
détecté, sur un horizon fini. Si pour chaque état la masse conditionnelle des
tests révélant un échec est au moins f, cette masse résiduelle est au plus le
produit des (1−f). L'état peut contenir tout l'historique. L'indice est le
nombre d'étapes restantes moins un. Pour ne raisonner que sur les historiques
accessibles sans détection, restreindre les états ou compléter les transitions
hors support de façon à respecter les hypothèses. Aucune hypothèse iid.
exploration_floor traite la somme des minorants individuels. Le fichier lean.log
liste les axiomes. Cette preuve ne vérifie ni un robot ni une loi de tirage réelle.

## Application sous hypothèses supplémentaires

Geler modèle, décodeur, protocole, graines de simulation, états, labels et critère.
Sur N paires dont au moins B défectueuses, tirer sans remise, avec probabilité
ε d'exploration uniforme parmi les paires restantes et une politique quelconque
sinon. Après t succès, les B défauts sont toujours présents. Chaque paire a
probabilité au moins ε/(N−t). Donc f au pas t vaut au moins εB/(N−t).
Après N−B+1 tests le risque est nul par comptage. Le lien entre états accessibles
et ce dénombrement est un argument sur papier, pas encore formalisé.
Les fractions exactes dans tools/check.py donnent pour N=100, B=5 et risque
maximal 5% des budgets suffisants de 45, 70 et 91 pour ε=1, 1/2 et 1/4.
Le premier cas retrouve C(95,k)/C(100,k). Le majorant est conservateur pour
une bonne politique adaptative. Il ne prouve aucun avantage de Markov.
Ce risque est celui de manquer tous les défauts si la banque en contient au
moins cinq. Ce n'est pas une probabilité a posteriori de fiabilité ni une
garantie en dehors de la banque. Toute modification du modèle exige un nouvel audit.

## Exemple fini

Deux signes indépendants, cible et fond, évoluent par multiplication par la
même action ±1. Chaque coordonnée permet de prédire exactement son propre futur.
Les distributions marginales sont les mêmes. Pour choisir une action qui
rendra le premier signe positif, le code cible donne 4 succès sur 4, le fond
au mieux 2 sur 4. Énumération exhaustive Python, sans entraînement.
Cette obstruction s'inscrit dans les travaux existants. Une contribution
potentielle serait de relier une perte observée à un budget d'audit formel
sur des interventions qui identifient la tâche. Aucune priorité revendiquée.

## Antériorités à examiner

- [Chen, 16 décembre 2026](https://arxiv.org/abs/2612.26987) et [ses preuves Lean](https://github.com/jsmy-CTH/why-jepa-can-fail).
- [Kossen et al., Active Testing](https://proceedings.mlr.press/v139/kossen21a.html).
- [Waudby-Smith et Ramdas, échantillonnage sans remise](https://arxiv.org/abs/2006.04347).
- [Audit pondéré sans remise](https://arxiv.org/abs/2305.06884).
- [Suivi indépendant des annonces et tests de directions](https://jepa.fyi/pulse/solved-jepa-tracker/).
