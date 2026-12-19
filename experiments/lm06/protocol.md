# LM-06 · protocole exploratoire du 19 décembre 2026 avant calcul

Un poids de la table de trigrammes qui dépend du contexte aide-t-il le
Transformer à prédire les caractères suivants ? Reprendre LM-02, mêmes
partitions, AdamW à 0,003, 400 lots de 16 fenêtres de 64 cibles, graines
601–608. Le vocabulaire et les comptes de la table proviennent de
l'entraînement. La table avec repli est celle de LM-02. Aucun ajustement
sur les derniers 10 % réservés au test, déjà utilisés dans les autres études.

Scores du modèle = scores du réseau + b(contexte) × log q, sauf pour la
première cible. q est la loi de la table pour les deux derniers caractères.
Estimer b avant entraînement sur le dixième de calibration. Minimiser
la perte logarithmique de la table seule sur la grille 0,50 à 1,50 par
pas de 0,05, départage en faveur du poids le plus proche de 1 puis du
plus petit. Groupe vide, b=1. Les poids sont gelés pendant l'apprentissage.

- backoff, b=1, référence LM-02.
- global, un seul b.
- count, quatre classes d'effectif du contexte, seuils 10, 100 et 1 000.
- adaptive, croiser ces classes avec trois niveaux de surprise attendue
  (entropie de q en nats, seuils 1,5 et 2,5). Chaque seuil appartient à
  la classe supérieure. Le caractère à prédire n'entre pas dans la règle.

Critère principal sur la perte finale du réseau en nats par caractère.
Sur chaque livre, la borne supérieure unilatérale de Student appariée
doit être négative pour adaptive moins backoff et adaptive moins global.
Bonferroni sur quatre contrastes, risque familial 5 %. Les autres mesures
sont descriptives. Comparer à count pour isoler l'apport de l'entropie.
Comparer aussi à la même table adaptative appliquée seulement en inférence
au réseau entraîné avec b=1. Rapporter les pertes de calibration de la table,
les pertes finales par niveau d'entropie, les poids et le temps de préparation
et d'entraînement. Égalité des mises à jour, pas du temps ni de l'accès
aux données de calibration entre backoff et les autres méthodes.
