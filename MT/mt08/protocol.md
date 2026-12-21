# MT-08 · Plan avant calcul, 21 décembre 2026

Question : les prédictions de MT-06 donnent-elles une meilleure
initialisation à un réseau entraîné par gradient ? Transférer ses
probabilités, sans injecter ses matrices dans les couches d'attention.

Reprendre les quatre livres, les découpes, les graines 70 à 72 et le
Transformer de MT-07. Conserver les fenêtres causales de 32 octets et
les mêmes 16 dernières positions au test. Ajouter aux logits du réseau
une table entraînable indexée par les deux derniers octets. Lister les
paires ayant un successeur dans l'apprentissage. Pour les paires absentes
et la première position d'entraînement, utiliser le même unigramme fixe.
Initialiser la dernière projection du Transformer à zéro dans les trois
variantes pour reproduire exactement la distribution de départ.

1. Spectral : logarithme de la prédiction autonome de MT-06, rang 64,
   deux octets de contexte, 1 % d'unigramme.
2. Aléatoire : logarithme de l'unigramme avec bruit gaussien d'écart
   type 0,01 par logit, générateur indépendant. Le Transformer a les
   mêmes poids aléatoires dans les trois variantes.
3. Trigramme : logarithme du trigramme lissé de MT-06.

Témoin supplémentaire : Transformer seul de MT-07 avec sa projection
aléatoire d'origine. Même suite de lots par graine dans les quatre bras.
Exclure les premières positions sans paire de la perte des quatre bras.
AdamW à 0,003 sur le réseau, SGD à 1 sur les lignes de table utilisées
avec perte moyenne par lot. Vérifier que les poids de la table changent.

Évaluer après 0, 32, 128 et 512 pas fixes. Comparaison principale
à 128 pas, supérieure si la perte spectrale est strictement plus faible
en moyenne sur trois graines pour chaque livre face au départ aléatoire
et à la moyenne publiée du Transformer à huit secondes de MT-07.
Rapporter séparément le trigramme, le Transformer aux mêmes pas,
la perte initiale et le coût CPU cumulé sur un fil, construction et
ajustement compris, évaluations exclues. Aucun arrêt choisi sur le test.
Une mesure au-delà de huit secondes ne vaut pas comparaison à budget égal.
Les données ont déjà servi aux études précédentes, sans nouveau corpus.
