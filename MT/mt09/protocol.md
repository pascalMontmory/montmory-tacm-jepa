# MT-09 · Plan du 21 décembre 2026 avant calcul

Tester si le signal spectral de MT-06 améliore une correction neuronale
du trigramme à capacité comparable. Même corpus, mêmes découpes, fenêtres,
tirages et trois graines que MT-08. Comparaison principale à 512 pas.
Étape intermédiaire à 128 pas. Aucun réglage à partir du test.

Le petit Transformer de MT-07 fournit un état causal h par position.
La prédiction contient une correction linéaire de h et une combinaison
des logarithmes de deux distributions figées. La première est toujours
le trigramme lissé de MT-08 avec masse de rappel 10. Les paires inconnues
utilisent l'unigramme. Les deux tables occupent le même espace dans
tous les bras. Les 256 sorties linéaires et le logit de pondération sont
initialisés à zéro. Le poids de la deuxième table commence donc à 0,5.

- spectral : deuxième table spectrale de rang 64, poids sigmoïde d'une
  fonction affine des 48 coordonnées de h.
- frequency : même architecture et même nombre de coefficients actifs,
  deuxième table trigramme avec masse 1 au lieu de 10 au dernier niveau.
  Le bigramme de rappel est identique.
- global : deuxième table spectrale et poids scalaire unique appris.
  Utiliser la même couche sur un vecteur constant nul, seul le biais
  agit sur le poids.
- single : deux copies du premier trigramme. L'écart nul désactive
  exactement la pondération et donne le témoin à une seule source.

Les logits valent correction + log P₁ + poids × (log P₂ − log P₁).
AdamW à 0,003, mêmes lots de 32 fenêtres par graine et pas dans les
quatre bras. Les deux tables sont fixes pour isoler leur contribution.
Compter séparément paramètres, stockage et temps CPU, un fil par livre.
Les coûts de construction font partie de l'apprentissage. Les temps
d'évaluation sont exclus. Pas de limite de temps dans cette étude.

Critère principal descriptif : le spectral adaptatif doit battre à la
fois frequency et single en bits par octet sur chaque ouvrage en moyenne
sur les trois graines. Comparaison secondaire à global pour isoler
l'adaptation au contexte. Rapporter les différences appariées, le poids
moyen et sa dispersion sur le test. Le score de MT-08 avec trigramme
entraînable sert de repère externe. Le test réutilise les mêmes passages.
