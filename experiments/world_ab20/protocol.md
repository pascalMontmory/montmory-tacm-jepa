# AB-20 · 18 décembre 2026 · Contextes réservés

Pilote exploratoire. Peut-on dépenser les 64 cibles d'AB-19 plus utilement
par sélection active ? Comparer un plan factoriel 2×2 : perte auxiliaire
simple ou seuil Anchor v0, acquisition uniforme ou par incertitude.
Ajouter SIGReg et SADL sans supervision comme références de sonde seulement.

Aux quatre signes du monde AB ajouter dix signes de nuisance indépendants
de la tâche, renouvelés à chaque instant. Par graine, permutation des 1024
contextes, 512 d'apprentissage et 512 de test. Chaque moitié contient
8192 entrées distinctes. Les lots JEPA et les ancres ne voient que les
contextes d'apprentissage. Énumérer tous les états test pour l'évaluation.
Les bits A et B restent observables dans les quatre premières coordonnées.
On teste le transfert à des combinaisons de nuisance inédites, avec le
même mécanisme cible. Aucun changement de règle, aucune image.

Encodeur 14→32→4 SiLU, reste du modèle AB-19 inchangé. Douze graines
201000 à 201011. 300 pas Adam 0,003, lots de 128, mêmes 16 directions
par pas. SIGReg 0,03, perte auxiliaire 0,25 et seuil AB-19. Avant les
pas 1,76,151,226, présenter 256 nouvelles entrées sans remise parmi les
8192 états d'apprentissage. Même permutation dans les quatre bras. Choisir
16 à chaque vague. Première vague commune uniforme, puis 16 premières
entrées aléatoires ou 16 plus petits logits absolus de la tête courante.
Aucun accès à Y pour choisir. Interroger ensuite le simulateur Y=B₁(t+2)
avec inversion indépendante de 10 %, bruit partagé par candidat entre bras.
Réutiliser toute la banque acquise. Contrôler les indices et les marges.
Les politiques actives reçoivent des cibles différentes selon leurs choix.

Critère principal : précision attendue de la tête directe après 300 pas,
moyennée sur les états réservés, bruit futur intégré exactement par
0,1 + 0,8 × fidélité au bit B₁ courant. Aucun réajustement de la tête.
Quatre contrastes appariés : actif moins uniforme à perte identique et
Anchor moins simple à acquisition identique. IC de Student 95 % simultanés
par Bonferroni sur quatre écarts. Signal exploratoire de gain si borne basse
positive. Mesurer aussi la tête après chaque vague de 75 pas, la précision
sur les états d'apprentissage, les coûts, les gradients, l'activation,
la MSE, et les lectures des quatre bits sur H bruité. Pour celles-ci
ajuster sur les 8192 états d'apprentissage par moindres carrés de population
avec bruit de 0,1 écart-type global, tester sur la moitié réservée.
Ces quatre sondes diagnostiques utilisent les bits propres après gel du
modèle. Aucun choix de checkpoint, aucune confirmation, aucun transfert
de l'arrêt garanti d'AB-15 à la sélection des exemples.
