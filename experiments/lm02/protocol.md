# LM-02 · protocole exploratoire avant mesure

Huit graines 201–208 par texte, Shakespeare et Fantine. 80 % initiaux
pour les comptes et les lots, 10 % pour le poids, 10 % finaux pour le test.
Transformer LM-01, 400 lots de 16×64 cibles, AdamW 0,003, mêmes lots et
initialisations. Compter les trigrammes des seuls lots vus par le réseau
(lecture préalable supplémentaire). Premier caractère de chaque fenêtre
sans correction. Contexte absent traité par la loi uniforme.

Ajouter aux logits le logarithme de (1-b) uniforme + b fréquences
conditionnelles. Comparer b=0, b=0,9, b calculé sur calibration en
minimisant le Brier du prédicteur de fréquences seul, borné à [0,0.999].
Contrôle supplémentaire par repli vers bigrammes lissés, masse 10 par
contexte de deux caractères. Mesurer aussi les tables sans réseau.

Critère principal par texte, perte finale en nats/caractère du modèle
calibré moins celle à 0,9. IC Student apparié bilatéral 97,5 % par texte
(Bonferroni pour deux textes). Retenir le calcul de poids si les deux
bornes hautes sont négatives et si les moyennes battent le réseau seul
et le repli. Autres écarts descriptifs. Chronométrer séparément les coûts.
Aucun réglage sur le test. Même nombre de mises à jour, pas même calcul.
