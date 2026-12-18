# AB-21 · 18 décembre 2026 · Pilote de diagnostic séparé

Question : à budget de 64 cibles, vaut-il mieux en réserver 16 pour
guider la pondération des 48 autres ou apprendre directement sur les 64 ?
Même monde, réseau, SIGReg, tête, poids auxiliaire 0,25 et 300 pas Adam
qu'AB-20. Douze graines fraîches 211000 à 211011. Les 512 contextes
test (8192 états) restent entièrement exclus. Parmi les 512 autres,
réserver les 16 derniers, un état uniforme par contexte, pour le diagnostic.
Les 496 restants alimentent tous les lots JEPA et une banque uniforme de
48 états sans remise. Les 64 cibles sont disponibles dès le premier pas.
Le bras utilisant les 64 pour apprendre reçoit les mêmes 16 états en plus
des 48. Les autres bras ne rétropropagent jamais par ces 16 observations.

Comparer six variantes appariées :
- full64, perte auxiliaire simple avec les 64 cibles.
- plain48, perte simple sur 48, sans consultation des 16 restantes.
- separate, pondération sur 48 pilotée par les 16 cibles réservées.
- shuffled, même règle avec permutation fixe des 16 cibles de diagnostic.
- self, même règle mais diagnostic sur les 48 exemples d'apprentissage.
- active64, référence de sélection active à 64 cibles sur les 496 contextes
  selon les quatre vagues d'AB-20. Bras secondaire, calendrier différent.

À chaque pas, pour les variantes pilotées, calculer sans gradient les
dérivées de l'entropie croisée par rapport à la tête affine (biais inclus).
Noter d la dérivée moyenne de diagnostic et gᵢ la dérivée pour un exemple
d'apprentissage. Attribuer poids 1,75 si gᵢ·d > 0 et 0,25 sinon. Normaliser
à moyenne un, puis appliquer ces poids détachés aux pertes des 48 exemples.
L'hypothèse est qu'une direction de descente commune à la tête peut aider
à transférer la lecture. Cette technique de repondération par alignement de
gradients n'est pas revendiquée comme nouvelle. Les 16 cibles influencent
le gradient indirectement. Elles ne constituent plus une validation
indépendante après adaptation. Le diagnostic non supervisé n'est pas testé.

Critère principal : précision attendue de la tête directe au dernier pas
sur la moitié réservée au test, précision calculée comme dans AB-20.
Quatre contrastes separate moins full64, plain48, shuffled et self,
IC de Student appariés avec Bonferroni sur les quatre écarts à 95 %.
Signal exploratoire à budget égal seulement si la borne basse face à
full64 est positive. Mesures secondaires : lectures de population des
quatre bits comme AB-20, MSE, gradients, temps et effectif de Kish des
poids. Contrôler après coup si les poids réduisent les contributions des
cibles inversées par le simulateur. Ne pas fournir ces inversions au
contrôleur. Pas de sélection de checkpoint, pas de campagne de confirmation.
