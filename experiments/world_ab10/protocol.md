# AB-10 · Décision à trois issues · 18 décembre 2026

Pilote préspécifié avant simulation, sans confirmation. Même loi marginale que
dans AB-09. Au sein de chaque graine tirer un seul lot de quatre signes
équiprobables, bruit normal 0,35, douze nuisances normales et rotation partagée.
Coupler les mondes via les mêmes Z. La cible Y est le produit des p premiers
signes avant bruit, multiplié par un retournement indépendant à 10 % (P1–P4).
P0 utilise un bit indépendant. P5 inclut en plus le signe de la première
nuisance avant rotation. Les cinq facteurs sont disponibles à un oracle
connaissant les axes. P5 est exclusivement un test de rupture hors calibration.

Pour k=1 à 4, calculer sur i<j la somme des produits de cibles pondérés
par le noyau harmonique homogène de degré k, divisée par la racine de la somme
des carrés des poids. Sous P0, à Z fixé, c'est un centrage nul avec variance
unitaire par annulation des covariances entre paires distinctes.
Calibrer directement le maximum de ces scores pour k≤3 (H3) et k≤4 (H4).
Les puissances des produits scalaires jusqu'au degré 4 sans retrait des traces
forment le témoin B4. Comparateur non linéaire V4 : précision sur la seconde
moitié d'une régression à noyau (1+x·y/16)^4, régularisation 0,1, ajustée sur
la première moitié. Diviser les ex æquo via un nombre uniforme indépendant.
Le maximum par ordre est adaptatif, sans chaîne de Markov.

999 lots de calibration, graines 9100000+, puis 1024 lots test 9200000+.
Garder 9300000–9399999 intacts. À n=256 et 512, trier les couples
(score,départage). Rejeter P0 au-dessus de son rang 950. Rejeter la famille
utile au-dessous du minimum de ses rangs 50. Utiliser P1–P3 pour H3 initial,
puis P1–P4 pour toutes les méthodes, H3 inclus. Conclure en faveur de
l'unique hypothèse non rejetée si exactement une est rejetée. Sinon indéterminé.
Ces décisions testent la compatibilité avec deux familles de lois données.
Le taux marginal de décision opposée à la vérité est au plus 5 % pour
chaque monde couvert et procédure fixée, sous échangeabilité entre calibration
et test, sans garantie simultanée ou conditionnelle aux seuils réalisés.
Le taux d'abstention et les décisions sur P5 ne sont pas bornés.

Variante séquentielle H4 pour P1–P4 : aux budgets 128, 256, 512 respectivement,
dépenser 1 %, 1 %, 3 % dans chaque sens (rangs 10,10,30 en bas et
990,990,970 en haut). Arrêt au premier verdict tranché. Risque maximal 5 %
par réunion des erreurs, sans indépendance entre étapes. Comparer au H4
fixe à 512, notamment sur P0, P4 et P5. Enregistrer les labels consommés
simulés, sans prétention de gain de temps. Contrôle d'utilité complémentaire
pour V4 : borne binomiale basse unilatérale à 95 % >70 % sur la moitié
réservée. Une faible précision ne prouve pas l'absence de signal. Conserver
les données, les échecs et les IC de Wilson ponctuels à 95 % par décision.
