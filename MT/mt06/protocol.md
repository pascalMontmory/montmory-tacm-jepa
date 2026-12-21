# MT-06 · Protocole avant mesure, 21 décembre 2026

Quatre livres du projet Gutenberg vérifiés par SHA-256. Retirer les
en-têtes et fins de fichier Gutenberg, convertir CRLF en LF et garder
les octets UTF-8. Apprentissage par livre sur les 80 premiers pour cent,
validation sur les 10 suivants, test sur les 10 derniers. Découpe aux
indices entiers inférieurs. Aucun ajustement des poids sur validation
ou test. Contexte causal des huit octets précédents autorisé à chaque
frontière. Aucune mise à jour des fréquences après apprentissage.

MT-06 remplace les réponses binaires de MT-05 par les nombres d'occurrences
des sous-chaînes, chevauchements compris. Matrice de Hankel avec le mot
vide et les octets individuels, blocs décalés d'un octet. Décomposition
spectrale sans gradient. Rangs 8, 16, 32, 64. Contextes 2, 4 et 8. Après
chaque multiplication, normaliser par la norme euclidienne si non nulle.
Ramener les scores finaux négatifs à zéro, normaliser et utiliser
l'unigramme si toute la masse est nulle. Alpha = 0,01 d'unigramme pour
la version autonome. Version interpolée, proportion de sortie spectrale
brute normalisée parmi 0,1, 0,5, 0,9 et 0,99, reste fourni par le bigramme.

Témoins de fréquences sur les mêmes octets. Unigramme avec une unité
de masse uniforme sur 256 octets. Bigramme, trigramme et modèle à cinq
octets avec lissage récursif (dix observations équivalentes de l'ordre
inférieur). Aucun pseudo-mot de début ou de fin.

Choisir par livre sur la validation uniquement le minimum de bits par
octet, séparément pour les familles autonome et interpolée. Départager
par rang, contexte puis proportion croissants. Évaluer les deux choix
et les quatre témoins sur tout le test. Critère de faisabilité, battre
l'unigramme avec le spectral autonome sur les quatre livres. Critère
comparatif, battre le trigramme avec la version interpolée sur les quatre.
Rapporter aussi le coût en paramètres du modèle spectral, les retours à
l'unigramme et la fréquence des scores négatifs. Aucune conclusion de
vitesse, de compréhension ou de comparaison avec un grand modèle.
