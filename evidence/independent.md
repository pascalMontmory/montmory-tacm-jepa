# Vérification indépendante des agrégats CPU · 17 décembre 2026

Le script Python standard relit les observations, vérifie les identifiants de graines et les dix pas par trajectoire, puis applique la règle stricte de dépassement de la 190ᵉ valeur sur 199. Pour les trajectoires, la valeur est le maximum sur dix pas. Les 710 taux et leurs seuils concordent avec les tableaux, ainsi que les 45 RMSE à une tolérance relative de 10⁻¹².

| Comparaison | Faux positifs sur 100 | Détections sur 100 | Discordances en faveur de chaque méthode |
|---|---:|---:|---:|
| Adaptative / mémoire, échelle, N = 64, d = 16, K = 8 | 1 / 8 | 96 / 87 | 11 / 2 |
| SADL / énergie, rampe | 7 / 4 | 100 / 100 | 0 / 0 |

La stratégie sans mémoire gagne 9 points sur ce cas d’échelle (McNemar exact bilatéral exploratoire, p = 0,02246, sans correction multiple). Les faux positifs observés diffèrent malgré le même niveau nominal. Sur la rampe, la saturation du taux de détection ne renseigne ni sur la précocité ni sur la capacité à corriger le défaut.

| N, d, K | RMSE PCG | RMSE avec variable de contrôle | Réduction |
|---|---:|---:|---:|
| 32, 8, 8 | 0,3430 | 0,2435 | 29,0 % |
| 64, 16, 8 | 0,9831 | 0,3346 | 66,0 % |
| 64, 16, 16 | 0,7089 | 0,2398 | 66,2 % |

Ces erreurs concernent 100 tirages de directions pour un seul lot décalé par configuration. La référence sphérique approximative provient du journal initial. Le script contrôle les agrégats sans régénérer les données, les gradients ni cette référence. Ces comparaisons conditionnelles aux seuils réalisés ne constituent pas une confirmation et ne mesurent aucun gain sémantique ou matériel.
