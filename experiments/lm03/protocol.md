# LM-03 · protocole exploratoire du 19 décembre 2026

À exposition égale, stratifier par rareté réduit-il la variance du gradient
et améliore-t-il la perte du prochain caractère sur les deux textes LM-02 ?

Graines 301 à 308. Même décodeur, mêmes partitions que LM-02. 600 pas AdamW
à 0,003, lots de 16 fenêtres de 64 cibles. Retirer au plus 15 fenêtres
finales pour obtenir 16 groupes égaux. Comparer tirage uniforme indépendant,
un tirage indépendant par segment du livre, et un par quantile de surprise
unigramme moyenne des 64 cibles (fréquences d'entraînement, tri stable).
Tirages avec remise entre lots. Initialisation et décalages intra-groupe
appariés. Aucune table à l'inférence.

Sur les poids du témoin uniforme après 200 et 600 pas, estimer la trace
de covariance du gradient complet sur 64 nouveaux lots par méthode.
Mesure secondaire, rapport à la trace uniforme. Critère principal,
perte finale de test rareté moins uniforme en nats par caractère, IC
Student apparié bilatéral 97,5 % par texte (Bonferroni). Retenir si les
deux bornes hautes sont négatives et si la rareté bat aussi le découpage
par position en moyenne sur chaque texte. Rapporter préparation et temps
d'entraînement, sans conclure à temps égal. Test déjà utilisé en LM-02.
