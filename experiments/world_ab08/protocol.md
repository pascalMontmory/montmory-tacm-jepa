# AB-08 · 18 décembre 2026 · parité et ordre des moments

Expérience complémentaire sur la tâche retardée AB. Le signe courant B est
uniforme, Y=B avec probabilité 0,9 et −B sinon. Pour chaque lot tirer quatre
signes indépendants S. Pour Pp, remplacer Sₚ par B fois le produit des signes
qui le précèdent, p=1,2,3,4. P0 conserve les signes sans modification.
Tous les codes ont la même loi marginale. Le produit des p premiers signes
restitue B dans Pp. Ajouter bruit gaussien d'écart-type 0,35 aux quatre
coordonnées et 12 coordonnées N(0,1) indépendantes, puis appliquer le même
changement de repère orthogonal dans tout le lot. Même Y, bruit et repère
entre codes. Un exemple par épisode. Deux budgets imbriqués n=128 et n=256.

Comparer Uₚ, moyenne sur i≠j des YᵢYⱼ gᵢⱼᵖ avec g produit scalaire.
Candidat antérieur max(U₁,U₂/8), U₃ seul, et H₃ moyenne de même type pour
g³−3g||x||²||y||²/(d+2). Combinaisons max(U₁,U₂/8,U₃/48) et max(U₁,U₂/8,H₃/48).
Les constantes 8 et 48 mettent les termes d'ordre supérieur sur une échelle
comparable, sans optimisation. Témoins à noyau gaussien exp(−distance²/32)
et polynomial (1+g/16)³. Tous utilisent exactement les mêmes labels et paires.
Coût matériel non comparé.

Calibration sur 999 lots par code, graines 8800000+, évaluation sur 1024 lots
par code, graines 8900000+. Réserver 9000000–9099999 pour confirmation.
Alerte si le score est strictement sous le minimum des 50es valeurs ordonnées
dans la famille utile. Niveau marginal au plus 5 % par code de cette famille.
Trois calibrations : P1 et P2 pour mesurer le risque hors famille sur P3 ;
P3 seul pour isoler l'ordre ; P1 à P3 pour comparer la polyvalence. P4 est
un test de rupture hors calibration à conserver. Rapporter Wilson à 95 %
conditionnel aux seuils. Critère descriptif, taux de P0 détectés sous
calibration P1 à P3 et fausses alertes P3. Aucune conclusion de déploiement.
Contrôles par calcul exact et implémentation indépendante prévue.
