# LM-04 · protocole exploratoire du 19 décembre 2026

Peut-on réduire de 25 % les cibles présentées au Transformer sans hausse
de perte supérieure à 0,010 nat par caractère (environ 1 % de perplexité) ?
Marge pratique choisie pour ce pilote, sans validation externe.

Même modèle, textes et partitions que LM-03, graines 401–408.
À chaque graine, même initialisation, AdamW à 0,003, fenêtres de 64 cibles.
Les quatre bras utilisent les mêmes fenêtres admissibles, tirées avec remise.
Les bras uniformes partagent les douze premiers indices de chaque lot.

- iid16, 600 pas de 16 fenêtres, référence à 614 400 cibles.
- iid12, 600 pas de 12, 460 800 cibles.
- equal, 600 pas de 3 par quartile de surprise unigramme moyenne.
- quota, 100 mêmes pas que equal, puis 18 gradients individuels par groupe
  à poids gelés. Estimer la trace de covariance V de chaque groupe.
  Choisir parmi les 165 quadruplets entiers positifs de somme 12 celui
  minimisant la somme des Vᵢ/(16 nᵢ), ordre lexicographique en cas d'égalité.
  Figer ces quotas pour 494 pas, poids 1/(4 nᵢ) par fenêtre. Les 72 fenêtres
  du diagnostic remplacent six mises à jour. Même budget total que iid12.

Critères de poursuite fixés avant les entraînements. Sur chaque texte, pour
la perte du prochain caractère sur le dernier dixième, borne supérieure
unilatérale de Student appariée sous 0,010 pour quota moins iid16 et sous
zéro pour quota moins chacun des deux contrôles réduits. Bonferroni sur
six contrastes, risque familial 5 %. Les autres comparaisons sont descriptives.
Rapporter temps CPU écoulé, coût du tri et du pilote. Le tri lit toute la
partition d'entraînement. Le budget mesure les cibles du réseau, sans
garantie de réduction du corpus requis ni du temps. Tests réutilisés.
