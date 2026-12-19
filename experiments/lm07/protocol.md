# LM-07 · protocole du 19 décembre 2026 avant mesure

Question exploratoire. La correction contextuelle de LM-06 améliore-t-elle
la prédiction d'un modèle préentraîné gelé au-delà d'un poids unique ?
SmolLM2-135M de HuggingFaceTB, révision 93efa2f097d58c2a74874c7e644dbc9b0cee75a2,
CPU float32, évaluation déterministe, aucun gradient. Aucun ajustement
des paramètres neuronaux. Quatre textes LM-06, mêmes nettoyages. Découper
par caractères en 80/10/10 avant tokenisation séparée sans tokens spéciaux.
Dans chacun des deux derniers segments prendre les 10 premiers blocs
disjoints de 257 tokens (ou tous les blocs complets si moins). Chaque bloc
repart sans cache et prédit 256 cibles. Aucune mise à jour en évaluation.

Sur les 80 % initiaux construire la loi unigramme lissée par une unité
totale uniforme. Repli des bigrammes sur cette loi, puis des trigrammes
sur les bigrammes, avec dix observations fictives à chaque niveau.
Pour la première prédiction de chaque bloc utiliser le bigramme seul.
Ajouter b log q aux logits du modèle puis renormaliser sur tout le
vocabulaire. Grille b = 0, 0,025, 0,05, 0,10, 0,20, 0,40. Minima de perte
logarithmique sur calibration par livre, premier minimum, b=0 si vide.

- Modèle brut, b=0. Global, un b par livre.
- Effectif, b selon le nombre d'occurrences du contexte de deux tokens
  (0, 1 à 9, 10 ou plus, première position dans 0).
- Adaptatif, croiser l'effectif avec l'entropie du modèle gelé avant
  correction, en nats, seuils 2 et 4 inclus dans la classe supérieure.
  L'entropie neuronale remplace celle de la table utilisée par LM-06.
- Témoins descriptifs calibrés globalement, mélange (1-b)p+bq sur la
  même grille et multiplication des logits bruts par 1, 0,9, 1,1, 0,8, 1,2.

Décision fixée avant score. Retenir la règle adaptative seulement si
la perte moyenne par token est strictement plus faible que celles du
modèle brut et du poids global sur chacun des quatre textes. Montrer
également les gains par bloc, sans traiter les positions ni les blocs
d'un même livre comme des répétitions indépendantes. Les textes sont
déjà connus du programme expérimental et leur présence éventuelle au
préentraînement est inconnue. Aucune conclusion sur la vitesse de formation.
