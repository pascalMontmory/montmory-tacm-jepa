# MT-07 · Plan du 21 décembre 2026 avant mesure

Comparer la prédiction du prochain octet sur les quatre livres et les
découpes de MT-06. Les 80 premiers pour cent servent à apprendre. Les
10 % suivants ne servent que de contexte à la frontière. Les 10 % finaux
sont évalués intégralement, sans mise à jour. Ces passages ont déjà servi
à MT-06. Aucun choix de paramètres selon les scores de MT-07.

Plafond commun de huit secondes CPU par apprentissage, un fil par
processus, hors importations, lecture des fichiers, mise en route des
bibliothèques et évaluation. Inclure l'initialisation des modèles,
l'optimiseur, les tirages, les mises à jour et l'apprentissage de la
lecture. Conserver uniquement les pas achevés dans le délai. Enregistrer
le nombre de pas pour un rejeu déterministe. Trois graines 70, 71 et 72
pour chaque réseau. Le spectral est déterministe et s'arrête après un
ajustement. Pas de contrainte d'égalité des paramètres ni des passages
sur les données.

- Spectral autonome de MT-06, rang 64, deux octets, 1 % d'unigramme.
  Le coût passé de sélection sur MT-06 est exclu.
- Petit Transformer causal, un bloc, largeur 48, quatre têtes, couche
  interne 96, sans dropout. Entropie croisée du prochain octet.
- Variante de type JEPA avec le même encodeur de contexte. Le prédicteur
  apprend par erreur quadratique la représentation normalisée de l'octet
  futur isolé, donnée par une copie de l'encodeur mise à jour par moyenne
  exponentielle (0,99). Une lecture linéaire en parallèle sur les états
  de contexte détachés apprend par entropie croisée. Aucun gradient de
  classification ne traverse l'encodeur. La cible courte rend ce pilote
  spécifique à la prédiction d'octets.

Les deux réseaux utilisent AdamW à 0,003, lots de 32 fenêtres de 32
octets tirées uniformément, mêmes tirages par graine jusqu'au dernier
pas commun. Entraînement sur les 32 positions causales. Test par blocs
de 16 cibles, 16 octets historiques en plus des octets courants, soit
17 à 32 octets de contexte. Le dernier bloc est complété à droite et
seules les vraies cibles sont comptées.

Critère descriptif, bits par octet du spectral strictement inférieurs à
la moyenne de chacune des deux autres méthodes sur chacun des quatre
livres. Publier les scores par graine, les temps, les paramètres, la
moyenne pondérée par les octets et les écarts par ouvrage. Reprendre
le trigramme et le 5-gramme de MT-06 comme repères hors compétition.
