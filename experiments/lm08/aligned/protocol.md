# Complément LM-08 · effet de langue, avant les scores

Sur OPUS Books en-fr, prendre douze départs déterministes aux lignes
4 000, 14 000, ..., 114 000 (indices entiers à partir de zéro).
À chaque départ, donner à la mémoire les 1 024 paires de lignes précédentes,
puis évaluer les 40 paires suivantes. Séparer les lignes par un espace.
Si nécessaire, retirer les dernières paires jusqu'à tenir dans 2 048
tokens de chaque côté. Le premier token de l'extrait initialise le réseau
et entre dans la mémoire, les autres sont prédits. Préfixe et extrait
tokenisés séparément. Pas de réinitialisation en cours de passage.

Modèle, grille et pondération en ligne de LM-08. Comparer les gains
brut moins mémoire en bits par caractère Unicode prédit et en réduction
relative du nombre de bits (même texte). Rapporter aussi la réduction de
perplexité et les tokens par caractère. Comparer les deux langues par
paire, sans traiter les passages comme indépendants. Les segments alignés
peuvent comporter des erreurs et des changements d'ouvrage. On ne contrôle
pas la langue originale ni l'entraînement du tokenizer ou du modèle.
