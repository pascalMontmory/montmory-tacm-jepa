# Revue contradictoire de SADL · 17 décembre 2026

Lecture indépendante de [Sun et al., version 1](https://arxiv.org/pdf/2611.21596v1) et du [code des auteurs](https://github.com/zju3dv/SADL/blob/dc19e23622091251d84ce31cf69b6f8c9e5c493c/src/model/collapse_study/regularizers.py#L766-L788). Les chiffres ci-dessous proviennent des tableaux publiés. Aucun entraînement des auteurs n’a été relancé ici.

## Deux événements donnent les mêmes décomptes

* Le tableau 14 classe les graines à la fin de l’époque 2 selon la fraction d’énergie centrée de l’encodeur, avec effondrement si fH < 0,05. Pour LeWM à quatre tâches sous Flash + SIGReg, les graines 0, 123, 21, 3072 et 42 franchissent ce seuil vers le bas. Avec SADL, aucune des dix ne le franchit. Les cinq autres graines témoins sont classées dégradées. INTACT n’a que trois graines dans ce tableau.
* Le tableau 13 mesure à l’époque 1 une baisse de rang effectif relativement au témoin MATH, avec bootstrap sur les trajectoires. Il donne aussi 5/10 contre 0/10. La variante excitation seule atteint également 0/10 sur ce critère. Ces chiffres ne justifient pas de doubler l’effectif ni d’attribuer l’effet à la transmission.

Sur les paires du tableau 14, le test exact bilatéral de McNemar donne 2 × (1/2)⁵ = 0,0625 sous symétrie et indépendance des paires discordantes. Ce calcul exploratoire illustre l’incertitude sur l’effet binaire. Il ne teste ni la réussite en contrôle ni les valeurs continues de fH.

## Un écart testable entre article et programme

Dans le mode `reference_excitation_free_energy`, la demande détachée vaut q = √(qreg × qexc) pour α = ½, avec qreg = clip(1 − D(Z)/D(0), 0, 1). L’offre k est le minimum des capacités d’excitation de H et de transmission de H vers Z détaché. La pénalité vaut max(0, log(q + ε) − log(k + ε))². Les échelles de ridge côté H restent différentiables. La référence D(0) est mémorisée, sans historique des anomalies. Il faut renouveler cette référence si la taille du lot change pour SIGReg.

L’algorithme 1 ajoute aussi ε aux deux facteurs avant interpolation. Quand H = Z = 0 et D(0) > 0, le code donne 0 et le pseudocode donne (log 2)² avant pondération. La différence de valeur ne garantit aucun gradient de sortie du collapse. Pour comparer TACM, conserver le programme comme référence et isoler la variante de l’article.

Un test discriminant fait varier la composante commune de H en maintenant Z sain et aligné, puis dégrade séparément l’alignement et enfin Z. Mesurer l’alerte et la correction séparément. Comparer à fH seul, à SADL excitation seule et à SADL complet avant d’attribuer un gain à la mémoire.
