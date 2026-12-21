# MT-02 · Plan du 21 décembre 2026 avant mesure

Un modèle apprend à partir de mots binaires de zéro à sept bits et de
leur classe finale, depuis l'état zéro. Il doit ensuite compléter la
relation (état de départ, mot de huit bits, état final) dans les trois
directions. Les 256 mots de test sont tous nouveaux. La classe est
supposée identifier entièrement l'état. Aucun apprentissage inverse.

Deux relations à cinq états. La première calcule le reste modulo cinq.
La seconde a pour destinations, dans l'ordre des bits 0 puis 1, les
paires (0,1), (2,3), (4,0), (1,1), (0,2) pour les états 0 à 4.
Cette seconde table rend certaines inversions ambiguës ou impossibles.

Pour chaque relation, 20 permutations identiques entre méthodes, graines
4000 à 4019, préfixes de 26, 64, 128 et 255 observations. Méthode principale
figée de MT-01, complétion de rang cinq et projection discrète. Témoin
direct par lecture des couples de mots observés p et pb. Pour une transition
absente, prédire la destination la plus fréquente des couples observés
pour ce bit, puis la plus petite classe en cas d'égalité, zéro si aucun.
Aucune des méthodes ne reçoit les tables de référence.

Mesure exhaustive, ensemble des solutions exactement égal pour chacun
des 1 280 couples (départ, mot), 1 280 couples (mot, arrivée) et 25 couples
(départ, arrivée). Compter aussi séparément les ensembles vides, uniques
et multiples. Succès si toutes les requêtes des trois directions sont
exactes pour un tirage. Seuil descriptif de 18 succès sur 20 par relation
et couverture. Rapport des gains et pertes appariés. Contrôle positif
obligatoire à 255 observations. Les trois directions sont des lectures
du même tenseur et leurs succès complets sont donc équivalents.
