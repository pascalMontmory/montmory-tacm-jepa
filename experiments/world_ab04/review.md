# AB-04 et AB-05 · relecture indépendante du 18 décembre 2026

À partir des deux CSV de scores, j’ai vérifié avec la bibliothèque standard les identifiants des lots, reclassé les couples (score, départage) puis recompté les alertes. Les 392 lignes du résumé AB-04 et les 70 lignes du résumé AB-05 concordent pour les seuils, effectifs et taux, y compris les certificats 5-NN recalculés par queue binomiale exacte. Les scores individuels et leurs données sources n’ont pas été régénérés.

Chaque case donne les **alertes sur E3m / fausses alertes sur E3**, sur 512 lots pour chaque code, avec 128 étiquettes et σ = 0,35.

| Scénario | Noyau normalisé | Ridge | Maximum gaussien sur axes | Maximum linéaire sur axes | 32 directions |
|---|---:|---:|---:|---:|---:|
| AB-04, d = 2 | 490 / 24 | 280 / 21 | — | — | — |
| AB-04, d = 16 | 53 / 20 | 148 / 18 | — | — | — |
| AB-05, axes initiaux | 63 / 18 | 146 / 19 | 475 / 24 | 426 / 33 | 40 / 20 |
| AB-05, rotation | 63 / 18 | 146 / 19 | 33 / 23 | 208 / 22 | 42 / 19 |

**Seuils.** Pour chaque code utile, le rang du nouveau couple parmi 400 est uniforme sous échangeabilité et départage continu indépendant. Utiliser le minimum des quatre seuils de rang 20 ne peut qu’abaisser le taux marginal de 20/400 pour ce code, même avec des calibrations appariées. Cela ne garantit ni 5 % conditionnellement à la calibration réalisée, ni 5 % pour une méthode choisie après examen du test. Par exemple 33/512 vaut 6,45 %.

**Limites.** La rotation préserve les distances et la pénalité ridge. Le maximum gaussien chute de 92,8 % à 6,4 % de détection. Les calibrations séparées mesurent le changement de performance de la procédure entière. Une rotation tirée par lot mesure une moyenne sur les repères. Les 32 directions ne couvrent pas toutes les stratégies de projection. E3m et E3 ont la même loi marginale, donc ces résultats portent sur l’association aux étiquettes. Le taux de certification 5-NN mesure une réussite de sonde, avec un sens opposé au taux d’alerte.
