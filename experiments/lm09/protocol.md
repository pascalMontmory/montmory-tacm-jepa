# LM-09 · protocole du 19 décembre 2026 avant mesures

Objectif, réduire le coût de la tête de sortie pendant l'entraînement
de SmolLM2-135M sans modifier le masque de supervision, le contexte,
le vocabulaire ou la perte. Reprendre uniquement le modèle LM-07 et le
texte 1342 de LM-08. Aucune étude de langue.

CPU float32, quatre threads, séquences de 512 cibles décalées d'un token,
un exemple par mise à jour. Deux régimes distincts, toutes les cibles ou
seulement les 128 dernières (simulation d'un masque de réponse).
Référence dense avec ignore_index. Comparer à la projection des seules
lignes supervisées puis à la même projection traitée par blocs de 128
avec calcul analytique des gradients de l'entropie croisée. En supervision
complète, la sélection seule se confond avec la référence.

Un processus neuf par configuration, même checkpoint et mêmes six
séquences successives du milieu du texte. SGD à 0,0001, sans élan, tous
les paramètres entraînables. Premier pas de chauffe puis cinq pas mesurés.
Rapporter médiane des durées complètes avec mise à jour et pic RSS du
processus (chargement inclus). Ordre des configurations mélangé, graine
909. Le CPU partagé limite la précision. Ni qualité finale ni débit GPU
ne peuvent être déduits de ces mesures.

Contrôle séparé à poids identiques sur les 512 premières cibles.
Écart absolu de perte ≤ 0,00001 et norme de l'écart de tous les gradients
divisée par la norme de référence ≤ 0,0001. Vérifier également sur un cas
irrégulier avec un dernier bloc incomplet. Ne retenir un gain de temps
ou de mémoire que si ces contrôles passent et si la médiane ou le pic
baisse d'au moins 5 % face au dense du même régime. Seuil exploratoire.
