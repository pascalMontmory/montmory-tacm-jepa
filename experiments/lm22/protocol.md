# LM-22 · Protocole avant entraînement

Question de LM-21. Le gain précoce persiste-t-il à 1 024 pas si le
coefficient du contrôle matriciel varie ? Même petit Transformer à poids
partagés sans biais, quatre livres LM-08, périodes disjointes de LM-21.
Graines 601 à 608 au décalage +131 072 octets et 701 à 708 à −131 072.
Même initialisation et mêmes tirages par paire, ordre mélangé. Lots de
8 fenêtres de 64 cibles, AdamW 0,003, 1 024 mises à jour.

Correction Z=(f−F)mᵀ de LM-21. G est le gradient brut de la matrice
partagée. Avant chaque lot, fixer le poids b. Après observation du gradient,
mettre à jour C et V par moyennes mobiles (poids du nouveau lot 0,05) de
−⟨G,Z⟩ et ||Z||², depuis zéro. Appliquer G+bZ, puis mettre à jour m comme
LM-21. Le coefficient courant ne dépend jamais du tirage courant.

- Dense, b=0.
- Fixe, b=1.
- Extinction, b=1 jusqu'au pas 256 puis décroissance linéaire à 0 au pas
  768 et arrêt complet de la correction.
- Adaptatif, b=1 jusqu'au pas 64 puis C/V borné entre 0 et 1, nul si V≤0.
- Combiné, produit des coefficients adaptatif et extinction.

Critère principal pour chacune des trois variantes, dans chaque série à
1 024 pas, gain moyen ≥ 0,01 nat par octet sur le dense, au moins 7 gains
sur 8, meilleure perte moyenne que le fixe et ratio médian des temps
appariés ≤ 1,10 face au dense. Rapporter tous les bras, les checkpoints
tous les 64 pas et les poids effectivement utilisés. Temps hors validation,
préparation incluse, CPU partagé. Aucune hypothèse de transfert à SmolLM2.
