# 2026-12-18 · AB-01 · pilote fixé avant simulation

Chaque variable A et B est un symbole à quatre valeurs (deux signes indépendants).
A suit par bit une marche à probabilité de maintien 0,99. Les parités temporelles
de B sont deux chaînes indépendantes avec maintien 0,90 à deux pas. Initialisation
stationnaire uniforme. Les transitions et bits sont indépendants sauf liens spécifiés.
Entrée unique au temps t. Tâche binaire fixée Y=B₁(t+2). Contrôle négatif
Y=B₁(t+1). Pas de fuite d'historique, épisodes indépendants entre lignes.

Deux coordonnées, variances unitaires en population. E1=A, E2=B, E3=(2A+B)/√5
(injectif, par bit). E3u=(A₁,B₁) conserve les deux facteurs utiles seulement.
E4=(A₁,A₂ B₁) masque B₁. E3r=(A+2B)/√5 vérifie l'effet du codage.
Prédicteur par table de moyennes conditionnelles, sondes majoritaires par code et
linéaires par moindres carrés avec constante. Même plafond de 16 entrées.
Comparer aussi l'optimum analytique pour éliminer le coût d'apprentissage des tables.
Objectif JEPA simplifié = MSE par coordonnée au pas 1, plus variante augmentée
de 0,03 SIGReg sur les représentations sources (16 directions communes par graine).
Aucun entraînement conjoint, aucun résultat sur le modèle complet.

399 lots de calibration E3u, graines 7100000+, puis 256 répétitions appariées
7200000+, 2048 épisodes apprentissage et 256 test par répétition. Seuil strict
au-dessus de la 380e valeur de calibration, par diagnostic, taux nominal 5 %.
Défaut ciblé = perte d'information utile à Y. Diagnostics instantanés moments,
spectre, radial, SIGReg, pont SADL (H=Z). Exploratoires temporels : score négatif
du maximum absolu des autocovariances de retard 2 après soustraction du carré
du retard 1 (moments bruts normalisés en population). Intervention : inverser
seulement B₁ à t, tester insensibilité, puis défaut de réponse signée d'une
sonde apprise sur Y (les deux signes doivent être corrects vis-à-vis de B₁).
Oracle supplémentaire requis pour localiser B₁. Ces diagnostics ne sont pas
les formules TACM historiques. Intervalles bootstrap 95 % appariés par épisode
de simulation complet (graine 7300000, 10000 rééchantillonnages), Wilson pour taux.
Pas de sélection ni confirmation. Conserver même les échecs. Vérification
indépendante par énumération des transitions. Réserver 7400000+ pour réplication.
