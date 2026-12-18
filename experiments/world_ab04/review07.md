# AB-07 · vérification indépendante du 18 décembre 2026

Le script relit les 26 379 lignes de validation, contrôle les graines et le départage commun, puis recalcule chaque seuil et les discordances par graine. Les cinq seuils et les 40 effectifs concordent avec le journal. Les bornes proviennent de queues binomiales calculées en nombres entiers au risque unilatéral de 1/260 chacune. Les extrémités sont arrondies vers l’extérieur au millionième avant soustraction.

**Les neuf critères passent avec les treize bornes simultanées.** Pour le candidat, les bornes supérieures de fausse alerte atteignent 0,2712 % sur E2, E3u et E3r, 0,4678 % sur EX et 5,6886 % sur E3. Le candidat détecte 1 015 lots E3m sur 2 048 (49,56 %).

| Comparateur | Candidat seul / comparateur seul | Gain en points | Borne inférieure en points |
|---|---:|---:|---:|
| Ridge linéaire | 946 / 25 | 44,97 | 41,2192 |
| 5-NN | 824 / 91 | 35,79 | 31,5505 |
| Ridge quadratique | 813 / 90 | 35,30 | 31,0762 |
| Moment polynomial | 664 / 41 | 30,42 | 26,7087 |

Ces garanties supposent des lots tests indépendants de même loi, conditionnellement à la calibration. Bonferroni tolère la dépendance entre méthodes. Le taux nominal de 3,5 % borne le risque marginal par code utile sous échangeabilité. Le code limitant est E3 pour le candidat, 5-NN et ridge quadratique, EX pour les deux autres méthodes. Les taux effectifs sur E3 diffèrent donc entre concurrents. Le signal est supervisé et la comparaison porte sur ces règles de calibration à budget d’étiquettes fixé. Aucune conclusion sur un taux effectif égalisé, les coûts ou la prévention du collapse en entraînement. Ce contrôle repart des scores enregistrés sans régénérer les simulations.
