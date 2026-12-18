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
