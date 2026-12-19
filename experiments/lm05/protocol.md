# LM-05 · protocole du 19 décembre 2026 avant entraînement

Question exploratoire. Peut-on remplacer quatre paires de fenêtres similaires
par quatre représentants tirés au hasard, sans dégrader la prédiction ?
Même Transformer, partitions et AdamW que LM-04. Shakespeare et Fantine,
graines 501–508, 600 mises à jour à 0,003, mêmes initialisations et mêmes
lots candidats de 16 fenêtres indépendantes de 64 cibles, avec remise.

- full, les 16 fenêtres, poids 1/16.
- short, les 12 premières, poids 1/12.
- random, les quatre premières paires consécutives, huit autres intactes.
- match, quatre paires disjointes choisies gloutonnement par distance
  euclidienne au carré entre histogrammes des 64 caractères cibles.

Dans les deux bras à paires, garder un membre par pile ou face indépendant,
poids 2/16, et les huit fenêtres intactes à 1/16. Aucun gradient pour
choisir les paires. Chronométrer la sélection et la durée totale hors
évaluation et diagnostics. Même nombre de cibles lues dans les candidats
de full et match, 25 % de moins traitées par le réseau pour match.

Critères de poursuite sur la perte finale de test en nats par caractère.
Sur chaque livre, la borne supérieure unilatérale de Student appariée
doit être sous +0,010 pour match moins full et sous zéro pour match
moins short. Risque familial 5 %, Bonferroni sur quatre contrastes.
Les autres mesures sont descriptives. Tests réutilisés.

Diagnostic aux poids finaux de full, sur 12 nouveaux lots d'entraînement
par graine. Calculer les gradients individuels et l'erreur quadratique
conditionnelle moyenne par méthode de réduction face au gradient des 16.
Comparer aussi à un choix glouton utilisant les gradients, inaccessible
avant calcul. Contrôle positif par introduction de quatre doublons exacts.
