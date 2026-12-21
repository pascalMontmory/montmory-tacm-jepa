# Montmory TACM-JEPA · registre de reprise

## 2026-12-18 · Cycle initial
Lire README.md, docs/methods.md, evidence/review.md, les protocoles et
mathematical_audit/paired_audit. La référence publique initiale est 260bf46.
La méthode de travail sépare source primaire, traduction mathématique, preuve,
contre-exemple, fidélité au code, contrôle expérimental et revue indépendante.
Pour chaque cycle ajouter ici un résumé daté, une commande vérifiable, le résultat
négatif éventuel et l'obligation suivante. Ne jamais écraser une campagne gelée.

### Veille
Annonce du 13 décembre non vérifiée à cette date. La page de Junhan Sun
https://davidsunok.github.io/ cite SADL et INTACT. La dernière activité publique
trouvée sur ses dépôts personnels est CLEAR-LeWM du 4 décembre. Distinguer sa
revendication de tout projet homonyme. Vérifier arXiv, zju3dv, DavidSunok et les
reproductions indépendantes. Chen arXiv:2612.26987 est une antériorité Lean
à étudier en priorité. SADL, appendice tableau 49, distingue déjà les deux
normalisations pour les petits lots. Ne pas présenter cette différence comme inédite.

### Priorités ouvertes
1. Poursuivre la preuve sans remise et la confronter à une énumération hostile.
2. Relier cette borne à une tâche contrôlée avec facteurs parasites. Tester les
   commandes opposées, leurs directions réelles et l'invariance aux fonds.
3. Mesurer l'erreur du gradient corrigé borné par seconde contre QR et SIGReg,
   puis tester de petits modèles si les critères préalables le permettent.
4. Suivre H1–H7, écarter les pistes réfutées, publier uniquement sur autorisation.

## 2026-12-18 · Dénombrement et contrôle des fonds

[Veille, hypothèses et rejeu](mathematical_audit/paired_audit/2026-12-18-sans-remise/README.md).
Annonce du 13 non authentifiée, X inaccessible. Chen v1 traite déjà la perte de la variable utile aux minima de deux objectifs. Aucune reproduction externe ce cycle.

Lean vérifie la conservation des défauts, le produit adaptatif et le risque nul après N−|D|+1 tirages pour D fixé. Les 3 072 cas hostiles atteignent la borne au pire. La remise invalide la coupure. La loi (2+b)a satisfait les marges mais dépend du fond.
[Instructions de reproduction](mathematical_audit/paired_audit/2026-12-18-sans-remise/README.md#rejeu-depuis-ce-répertoire).
Suite proposée : figer des blocs commande × fond avec tolérance physique, vérifier le tirage sur blocs et formaliser le passage de |D| à un minorant B. Ensuite reprendre la comparaison des gradients par seconde contre QR et SIGReg.

## 2026-12-18 · Monde AB demandé par Pascal
Lire [AB-01 à AB-03](experiments/world_ab/README.md) et la revue indépendante.
Décision pour la suite : garder E3r et E4 comme témoins obligatoires. S'appuyer
sur la cible future pour auditer l'utilité. Le masque constant rend impossible
une garantie depuis les seules trajectoires latentes. Le diagnostic croisé
suppose P(z) connue. Prochaine expérience à isoler dans un nouveau dossier :
estimer P(z) sans fuite ou remplacer les égalités de codes par un noyau sur
embeddings bruités. Comparer à une sonde supervisée simple à faux positifs
appariés sur données indépendantes. Ne pas réutiliser les graines 71, 72,
73, 75 et 76 × 100000 déjà utilisées, ni les réserves du protocole.
Rejeu indépendant sans dépendances : python experiments/world_ab/exact.py.

## 2026-12-18 · Minorant sur blocs sans remise

[Preuve, veille et contrôles](mathematical_audit/paired_audit/2026-12-18-blocs/README.md).
Annonce du 13 toujours non authentifiée. Deux dépôts Lean complémentaires repérés sur l'ordre d'apprentissage et SIGReg–VFE. Aucune reproduction externe.
Lean valide le produit tronqué pour B ≤ |D| et B = ⌈m/4⌉ si au moins m cellules directionnelles échouent parmi les blocs de quatre. Compter directement les cellules peut annoncer zéro risque contre 1/2 réel. Les 80 640 comparaisons exactes passent.
[Instructions de reproduction de l’audit par blocs](mathematical_audit/paired_audit/2026-12-18-blocs/README.md#vérification-cpu).
Suite de l'audit par blocs : formaliser que le mélange par tickets satisfait Policy pour tout reste accessible puis confronter les réponses physiques aux codes utiles et masqués, avec cible future et témoins E3r/E4. Garder la comparaison des gradients par seconde contre QR et SIGReg au programme.

## 2026-12-18 · AB-04 à AB-07, moments conditionnels et changement de repère
[Rapport](experiments/world_ab04/README.md) et [contre-calcul](experiments/world_ab04/review07.md).
Rejouer les bornes avec python3 experiments/world_ab04/check07.py.
Le maximum de deux U-statistiques invariantes à la rotation passe les critères
fixés dans AB-07, 1 015/2 048 détections contre 392 au meilleur comparateur
sur E3m. Il manque 1 033 lots. Diagnostic supervisé sur codes synthétiques.
Ne pas confondre l'échec de détection avec une garantie d'utilité.
Réserver de nouvelles graines hors des blocs 81 à 87 × 100000. Étape suivante :
tester une cible de parité à trois facteurs dont les moments d'ordre 1 et 2
s'annulent, évaluer une correction d'ordre 3 et des comparateurs à noyaux
à faux positifs appariés. Distinguer invariance aux rotations et robustesse au
changement de loi. Ne pas modifier les résultats gelés.

## 2026-12-18 · AB-08 et AB-09, parités et noyau cubique sans trace
[Rapport](experiments/world_ab08/README.md). Validation ciblée réussie pour
P1 à P3, mais 1 795/2 048 alarmes abusives sur P4 malgré une lecture oracle
à 89,35 %. Les alertes ne justifient pas une intervention automatique.
Rejouer les bornes avec python3 experiments/world_ab08/check09.py.
Prochaine piste : explorer une décision à trois issues (information attestée,
défaut étayé sous hypothèses, indéterminé) et un contrôle adaptatif de l'ordre
avec échantillons indépendants ou correction de multiplicité. Comparer à une
sonde non linéaire et au noyau harmonique d'ordre 4. Réserver les graines
déjà utilisées des blocs 88 à 90 × 100000. Ne pas extrapoler à JEPA entraîné.

## 2026-12-18 · AB-10 et AB-11, abstention et contextes répétés
[Rapport](experiments/world_ab10/README.md). Hors famille, l'abstention
n'empêche pas 895 faux défauts sur 1024 lots P5 avec H4 fixe. En contexte
caché stable, pour 512 étiquettes et une contrainte uniforme sur les clés,
plafond passif 5,2506 % et détection appariée 95,43 % sous le nul.
Rejeu depuis experiments/world_ab10 via python3 check10.py puis python3 refine.py.
Prochaine étape : comparer sous dérive partielle de f et bruit corrélé.
Distinguer risque d'erreur, abstention et coût réel pour répéter un contexte.
Tester les conditions d'identifiabilité et transférer vers un petit environnement
contrôlé avant toute prétention sur JEPA. Ne pas réutiliser 9100000–9399999.

## 2026-12-18 · Politique adaptative par tickets

[Veille, preuve et sortie brute](mathematical_audit/paired_audit/2026-12-18-tickets/README.md).
Identifiant de l'annonce du 13 retrouvé par copie indirecte, original X inaccessible.
Lean vérifie la borne sans remise pour un score arbitraire réduit modulo la taille du reste, avec mélange rationnel. Un choix périmé laisse seulement 1/2 de masse dans le cas hostile. Les 14 300 lois valides passent.
Rejouer avec `bash mathematical_audit/paired_audit/2026-12-18-tickets/replay.sh`.
Suite proposée pour l'audit sémantique : chercher deux codes de même réponse physique aux commandes opposées sur chaque fond mais d'utilité différente pour la cible future, avec témoins E3r/E4. Séparer défaut physique et perte d'information avant d'interpréter B. Puis reprendre les gradients par seconde contre QR et SIGReg.

## 2026-12-18 · AB-12, borne passive générale en Lean
[Preuve et limites](mathematical_audit/passive/README.md). Pour une règle de
verdict aléatoire sous plafond uniforme α, le risque sous le nul est au plus
α + 0,32 C(n,2)/M. Le modèle autorise l'observation du signe S indépendant.
Plafond 5,24951171875 % à 512 épisodes et M=2²⁴. Coefficient atteint à n=2.
Ne pas invoquer ce résultat pour des contextes choisis activement.
[Contrôle complet](evidence/lean-20261218/audit.json), 63 noms distincts.
Piste suivante : formaliser l'avantage actif sous dérive de la règle et
corrélation des bruits. Tester l'identifiabilité avant toute extrapolation.

## 2026-12-18 · AB-13, dérive et erreurs corrélées

[Calcul exact, preuve et limites](mathematical_audit/active/README.md).
À 256 paires et sous plafond conditionnel de dérive de 20 %, détection
du nul 94,10 %, fausse alerte ≤ 4,80 %. Avec des contraintes marginales
seules, le risque peut atteindre 40 %. À 30 % de dérive, un témoin à
orientation renouvelée reproduit le nul. Prochaine question : une réponse
physique stable suffit-elle à identifier l'information utile à la tâche ?

## 2026-12-18 · AB-14, action et information future

[Preuve, tables et limites](mathematical_audit/semantic/README.md).
Même loi des deux réponses relatives, précisions optimales de 90 % et 50 %.
Erreur minimax exacte de 20 points sur ces deux cas. Un reset à clé stable
ou des cibles différées changent ce qui est identifiable. Vérifier ensuite
la sensibilité à une clé instable et au choix de la tâche.

## 2026-12-18 · Collisions et tirage adaptatif

[Veille, preuve Lean et calcul exact](mathematical_audit/paired_audit/2026-12-18-collisions/README.md).
Annonce du 13 non authentifiée. Sur banque fixe à classes propres connues,
le minimum d'erreurs de lecture minore le nombre de collisions entre classes.
À fond fixé, 14 encodeurs sur 256 cachent une erreur. Sur E4, le risque de
manquer les quatre collisions sur seize paires atteint au plus 5 % après
8 tirages uniformes ou 12 sous politique hostile à ε=1/2. E3r reste injectif.
Rejeu avec `bash mathematical_audit/paired_audit/2026-12-18-collisions/replay.sh`.
Suite proposée pour les codes continus, réfuter le comptage naïf des voisins
puis formaliser la couverture des paires proches sous marge et contrainte
de Lipschitz. Garder la comparaison des gradients par seconde contre QR et SIGReg.

## 2026-12-18 · AB-15, arrêt anticipé

[Preuve et contrôles](mathematical_audit/sequential/README.md).
L'arrêt certain conserve le verdict sur chaque chemin. La règle accélérée
à 8 observations dépasse 5 % de fausses alertes dès 89 % d'accords sous U.
L'économie d'étiquettes ne mesure pas un gain de temps d'entraînement.

## 2026-12-18 · AB-16, petit JEPA temporel

[Modèle, poids et contrôles](experiments/world_ab16/README.md).
Sur dix graines, la pénalité C₁ seule égale le contraste C₁−C₂ sur B.
Les deux variantes dégradent la lecture de A face à SIGReg. Aucun avantage
spécifique établi. Étudier la préservation simultanée de A et B avant
d'augmenter la taille du modèle.

## 2026-12-18 · AB-17, contrôle de la persistance

[Rapport et données](experiments/world_ab17/README.md). Aucune des huit
variantes du petit JEPA ne passe les deux seuils sur douze graines.
La mémoire n'établit pas de gain face à la réaction instantanée.
Une mesure globale masque des écarts entre bits. Étudier une contrainte
par direction et mesurer les quatre lectures indépendamment.

## 2026-12-18 · Paires proches sans remise

[Preuve, contre-exemples et veille](mathematical_audit/paired_audit/2026-12-18-proximite/README.md).
Annonce du 13 non authentifiée. Lean établit que le minimum de violations
de marge pour un score 1-Lipschitz égale la taille minimale d'une couverture
des paires à distance strictement inférieure à deux marges. La borne par
tickets s'applique après chaque histoire sûre. Ajouter B₁/8 à E4 rétablit
la lecture parfaite du bit mais conserve quatre violations à marge 1/4.
Rejeu avec `bash mathematical_audit/paired_audit/2026-12-18-proximite/replay.sh`.
Suite proposée, certifier B par des paires disjointes même avec distances
incertaines, puis fixer l'échelle sur données indépendantes avant de comparer
les quatre lectures d'AB-17. Garder les gradients par seconde contre QR et SIGReg.

## 2026-12-18 · AB-18 et AB-19

[AB-18](experiments/world_ab18/) ne sépare pas statistiquement le spectre
de la moyenne. [AB-19](experiments/world_ab19/) atteint les deux objectifs
moyens avec 64 cibles, tout comme la tête simple. Le seuil conditionnel
peut laisser passer des erreurs [preuve Lean](mathematical_audit/learned/).
Priorité Anchor : mesurer les têtes directes sur des états inédits dans
un monde plus grand et isoler la sélection active des étiquettes. Conserver
les contrôles spectraux et un budget d'observations explicite.

## 2026-12-18 · AB-20, acquisition sur contextes réservés

[Résultats et rejeu](experiments/world_ab20/README.md). À 64 cibles,
la tête simple active atteint 85,58 % contre 83,38 % pour Anchor active.
Le gain de sélection face au hasard reste incertain. Le rejeu à exemples
fixés défavorise le seuil Anchor v0 pour les deux sources. Conserver la
perte simple comme référence. Une piste à tester est une banque séparée
pour le diagnostic, sans arrêt sur les exemples réutilisés pour apprendre.

## 2026-12-18 · Couplage avec codes incertains

[Preuve, veille et données](mathematical_audit/paired_audit/2026-12-18-appariement/README.md).
Annonce du 13 non authentifiée. Sous rayons simultanément valides, Lean
certifie une violation de marge distincte par paire disjointe dont la borne
supérieure de distance est strictement sous deux marges. Le risque sans remise
porte sur les arêtes observables. Aucun dépassement sur 50 625 configurations.
Dans 4 banques sur 625, aucune paire certifiée mais une violation inévitable.
Rejeu avec `bash mathematical_audit/paired_audit/2026-12-18-appariement/replay.sh`.
Suite proposée, certifier des triplets disjoints et compter les blocs testés,
puis calibrer rayons et marge indépendamment avant les quatre lectures AB.
Garder les gradients par seconde contre QR et SIGReg au programme.

## 2026-12-18 · AB-21 et AB-22

[AB-21](experiments/world_ab21/) ne montre pas de gain du diagnostic
séparé à budget égal. Dans [AB-22](experiments/world_ab22/), l'interaction
calendrier × sélection atteint +6,24 points, IC simultané [−0,10 ; +12,57].
Le classement actif initial utilise une tête aléatoire. Comparer les dates
après une phase supervisée commune et dissocier choix et accès aux cibles.

## 2026-12-19 · LM-01, entraînement autorégressif hors JEPA

[Protocole, preuves, mesures et rejeu](experiments/lm01/). La persistance
de l'horizon auxiliaire corrigée par probabilité inverse échoue au critère
sur Tiny Shakespeare. Depuis la racine, `python experiments/lm01/check.py experiments/lm01/raw.csv`.
Prochaine obligation proposée, isoler le rappel contextuel à temps égal.
Ce cycle est indépendant des expériences JEPA.

## 2026-12-19 · LM-02, calibration par la bibliothèque Lean

[Preuve, protocole, résultats et rejeu](experiments/lm02/). Import direct
de PRNG.CertifiedControl. Le poids quadratique échoue au critère principal
sur deux textes. Le mélange après entraînement bat la table seule dans les
16 paires, avec résultat partagé contre la grille. Vérifier sur de nouveaux
textes avec un réseau plus entraîné. Depuis experiments/lm02, lancer
`python check.py raw.csv posthoc.csv`.

## 2026-12-19 · LM-03, variance du gradient et composition des lots

[Étude et reproduction](experiments/lm03/). La stratification selon la
rareté réduit le bruit estimé au pas 200 en moyenne sur chaque texte.
Aucun gain final établi. Vérifier les trois études avec
`bash experiments/check_lm.sh`. Prochaine question, estimer sur données
d'entraînement si les moyennes de gradient entre groupes restent distinctes
au cours de l'apprentissage avant de lancer une nouvelle campagne.

## 2026-12-19 · LM-04, budget de cibles et seuil de réallocation

[Protocole, résultats et six preuves Lean](experiments/lm04/). Sur 64
entraînements, aucun des six contrastes ne satisfait le critère annoncé.
Pour quatre groupes et douze fenêtres, une dispersion des variances
estimées dans un rapport maximal de deux suffit à garantir l'optimalité
du partage égal. Les 16 diagnostics restent dans ce régime. Arrêt de cette
variante. Avant tout nouvel essai de quotas, vérifier sur l'entraînement
que la répartition peut changer et quantifier le gain maximal face au coût
du diagnostic. Rejeu des contrôles par `bash experiments/check_lm.sh`.

## 2026-12-19 · LM-05, redondance avant calcul du gradient

[Protocole, cinq résultats Lean et mesures](experiments/lm05/).
L'appariement par histogrammes échoue aux quatre comparaisons principales.
Une analyse complémentaire sur 192 lots établit que 126 ne permettent
aucun gain strict de précision du gradient, même en optimisant les quatre
paires après calcul des gradients. Les copies exactes injectées donnent
une erreur nulle. Arrêt de cette réduction systématique. Prochaine question,
mesurer la fréquence naturelle des copies exactes avant tout entraînement
sur un corpus plus répétitif. Contrôles par `bash experiments/check_lm.sh`.

## 2026-12-19 · LM-06, calibration conditionnelle et réplication

[Étude, preuves et données](experiments/lm06/). Les quatre contrastes
passent sur Shakespeare et Fantine. La réplication sur Alice et Jules Verne
en valide trois sur quatre. Les 32 paires favorisent la calibration
conditionnelle face au poids fixe, mais le contrôle en inférence retrouve
la majeure partie du gain. Vérifier par `bash experiments/check_lm.sh`.
Prochaine question, comparer à budget de calibration identique le réglage
des scores finaux du réseau gelé et celui de la table seule, sur des textes
nouveaux. Ne pas attribuer le gain actuel à l'optimisation du Transformer.

## 2026-12-19 · LM-07, SmolLM2-135M gelé

[Protocole, preuves, grilles et contrôle sur les fins de livres](experiments/lm07/).
La règle adaptative bat les deux références sur Fantine seulement. Le
mélange direct des probabilités, témoin descriptif, améliore les quatre
extraits puis les quatre fins de livres sans recalibration. Chaque table
utilise les 80 % initiaux du même texte. Le modèle reçoit des contextes
courts. Contrôles par `bash experiments/check_lm.sh`. Prochaine obligation,
comparer le mélange à un modèle doté d'un contexte plus long sur de
nouveaux ouvrages, avec un budget de mémoire et de latence explicite.

## 2026-12-19 · LM-08, mémoire en ligne et fenêtres de contexte

[Protocole, mesures et cinq preuves Lean](experiments/lm08/). Trois gains
sur quatre face au réseau brut à contexte long. Le contrôle restreint à
l'historique du réseau perd presque tout le gain observé sur Dumas et
Descartes. Distinguer effet de langue, tokenisation et composition du corpus
sur des passages alignés. Contrôles par `bash experiments/check_lm.sh`.

## 2026-12-19 · Complément bilingue de LM-08

[Douze paires OPUS Books](experiments/lm08/aligned/). Le gain relatif
favorise le français dans onze des douze paires selon les étiquettes
fournies, et dans les dix paires retenues après contrôle des langues.
Séparer modèle, tokenizer et sens de traduction demande d'autres essais.

## 2026-12-19 · LM-09, entraînement complet et projection sélective

[Mesures, cinq preuves Lean et code](experiments/lm09/). À masque constant
de 128 cibles sur 512, le temps médian du pas SGD baisse de 14,1 % puis
17,1 % en ordre inverse. Pic RSS légèrement supérieur pour la sélection.
Le calcul par blocs en supervision complète ne confirme pas le seuil de
5 % dans les deux séries. Contrôles par `bash experiments/check_lm.sh`.
Prochaine question, mesurer le point où le coût de sélection dépasse
l'économie de projection en faisant varier la fraction supervisée.

## 2026-12-19 · LM-10, graphe du décodeur causal

[Décodeur, preuves et mesures](experiments/lm10/) et [liens avec PRNG](experiments/lm10/Graph.md).
Limiter les requêtes au dernier bloc préserve les sorties sélectionnées
si le contexte reste disponible. Sur un lot, le gain global de 2,53 %
reste sous le seuil fixé. Retirer également les 384 premières sources
induit une erreur relative de gradient de 18,98 %. La borne en variation
totale contrôle chaque coordonnée à valeurs fixées.

## 2026-12-19 · LM-11, borne préalable des scores

[Preuves, graphe et résultats](experiments/lm11/). Sur quatre extraits,
le majorant par extrêmes ne retire aucun bloc. À 1 % de masse et par
blocs de 16, les poids exacts avec normalisateur partiel permettent
38,39 % de retrait contre 39,93 % avec le normalisateur complet.
Priorité à une borne préservant les corrélations entre coordonnées.

## 2026-12-19 · LM-12, corrélations entre canaux

[Preuves et résultats](experiments/lm12/). Au rang 48 et à 1 % de masse,
l'ACP retire 15,90 % des scores contre 9,22 % avec les premiers canaux.
Le calcul par paire coûte davantage que le retrait. Une réutilisation
idéale des produits partiels avec préparation gratuite ne dégagerait
que 2,75 % d'économie sur les multiplications des scores.

## 2026-12-19 · LM-13, variance conditionnelle et partage des valeurs

[Preuves et mesures](experiments/lm13/). Partager le préfixe par paires
sur les neuf têtes donne 17,40 % d’erreur relative. Conserver les masses
et limiter le partage aux têtes 3 et 4 donne entre 0,63 % et 0,98 % sur
quatre fenêtres adjacentes. Le compte de produits évités reste à 5,45 %
dans l’attention étudiée. Prochaine vérification utile, mesurer les gradients.

## 2026-12-19 · LM-14, carte des 270 têtes et gradients

[Mesures et preuves](experiments/lm14/). Les deux têtes LM-13 passent les
seuils sur quatre passages distincts mais représentent 0,079 % des produits
QK et AV sur les 30 blocs. Le partage simultané sur 35 têtes dans 17 blocs
atteint 3,024 % d'erreur relative de gradient malgré la sélection locale.

## 2026-12-19 · LM-15, moments des MLP et gradients sélectifs

[Preuves et résultats](experiments/lm15/). À 6,25 % de canaux retirés,
les seconds moments améliorent la sélection mais les gradients dérivent
de 39 à 72 %. Le gel des neuf matrices choisies conserve la perte à poids
fixes et produit 6,92 à 8,86 % d'erreur. Avec des masques par canal et
1 % d'erreur admissible, le plafond observé sur quatre passages distincts
reste sous 0,61 % des produits des MLP avant et arrière.

## 2026-12-19 · LM-16 à LM-20, apprentissage à budget fixe

[Sept résultats Lean et 112 entraînements](experiments/lm16-20/).
Le contrôle des fréquences réduit la variance du gradient du biais de
79,01 % puis 75,88 %, pour seulement 0,000443 puis 0,000410 nat par octet
gagné. Les cinq pistes échouent au seuil de 0,01 à 256 mises à jour.
La projection de sortie de SmolLM2-135M ne possède pas ce biais.

## 2026-12-19 · LM-21, correction matricielle sans biais

[Étude et preuves](experiments/lm21/). Sur le petit Transformer à poids
partagés, 24 paires favorables sur 24 à 256 pas, puis 4 sur 8 à 1 024 pas
dans la série prolongée. Deux populations de SmolLM2 à checkpoint fixe
montrent une réduction de 16,20 % et 19,02 % de la variance du gradient
de la matrice partagée. La convergence de SmolLM2 reste à tester.

## 2026-12-19 · LM-22, correction adaptative et extinction

[80 entraînements, transfert et preuves Lean](experiments/lm22/).
Le coefficient adaptatif gagne 13 fois sur 16 face au témoin dense,
mais 8 fois sur 16 face au fixe. L'extinction progressive ne dépasse
pas le fixe en moyenne. Sur deux nouvelles populations de SmolLM2 à
poids fixes, les coefficients de LM-21 réduisent la variance du gradient
de la matrice partagée de 21,42 % et 18,56 %.

## 2026-12-19 · LM-23 et LM-24, temps égal et ajustement réel

[LM-23](experiments/lm23/) compare les corrections à temps CPU égal.
Le fixe gagne 7 paires sur 8 à deux secondes dans chacune des séries.
À quatre secondes, les deux corrections gagnent chacune 10 paires sur 16.
[LM-24](experiments/lm24/) applique la correction à SmolLM2-135M pendant
douze pas SGD sur tous les paramètres. Les deux passages donnent des
écarts de signes opposés. Aucun des critères principaux n'est atteint.

## 2026-12-21 · LM-25, mémoire et classement contrastif

[LM-25](experiments/lm25/) évalue SmolLM2-135M gelé sur 100 calculs en
deux étapes. L'hybride réussit 78 cas contre 80 en brut. Le contraste
et le témoin neutre font les mêmes choix (81 réussites). Le contexte de
deux jetons de la table est constant. Un prochain test devrait distinguer
les opérandes et garder un témoin neutre. Vérification hors ligne avec
`python3 experiments/lm25/check.py experiments/lm25/results`.

## 2026-12-21 · LM-26, apprentissage spectral

[LM-26](experiments/lm26/) reconstruit les dix transitions du reste
modulo cinq. Le contrôle complémentaire avec Adam et erreur quadratique
égale les 3 328 succès du modèle spectral. La question ouverte porte
sur la couverture partielle des exemples courts. Vérifier avec
`python experiments/lm26/check.py experiments/lm26/results`.
