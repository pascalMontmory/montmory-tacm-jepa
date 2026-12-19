# LM-01 · protocole exploratoire du 19 décembre 2026

Question principale fixée avant entraînement. À exposition égale, persister
sur un horizon avec correction inverse bat-il le tirage indépendant ?
Écart de perte moyenne du prochain caractère sur le dernier dixième
de Tiny Shakespeare, en nats, persistant moins indépendant, IC de Student
apparié à 95 % sur les graines 101 à 108. Poursuivre la persistance si
la borne haute est négative et si la moyenne bat aussi le prochain
caractère seul. Sinon arrêter cette variante. Les autres écarts sont descriptifs.

Transformer causal CPU, un bloc, largeur 48, 4 têtes, contexte 64, caractères.
400 mises à jour AdamW (0,003), lots de 16 fenêtres du premier 90 %,
mêmes poids initiaux et fenêtres dans chaque paire. Évaluation finale
uniquement, sans tête auxiliaire. Mesurer aussi la durée d'entraînement.
Pas de conclusion à calcul égal ni d'extrapolation aux grands modèles.

Perte principale + 0,3 fois la moyenne des pertes à +2 et +4.
Comparer la référence sans auxiliaire, la moyenne exacte, puis une seule
tête tirée par lot avec poids 1/(2q). Premier tirage uniforme. Ensuite
q de répéter vaut 1/2, 27/40 (mémoire 0,35 de controllers/policy.py
avec proposition uniforme) ou 13/40 (contrôle opposé). Restreindre les
auxiliaires aux positions du contexte dont la cible figure déjà parmi
les cibles principales. Aucun accès au test pour la politique.
