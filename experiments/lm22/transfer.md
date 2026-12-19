# Test complémentaire SmolLM2, avant les nouveaux calculs

Vérifier le transfert du coefficient entre passages à checkpoint fixe.
À partir des deux populations LM-21 (8 192 et 16 384), choisir séparément
b = clip(−moyenne du produit scalaire G·Z / moyenne de ||Z||², 0, 1).
Appliquer sans adaptation ces deux nombres aux populations de même taille
commençant respectivement à 12 288 et 20 480. Même calcul LM-21, quatre
fenêtres par livre, moyenne des états estimée 512 tokens avant chaque
population, fréquences exactes de la population. Comparer les traces de
covariance de la matrice liée pour b=0, b=1 et le poids transféré.
Ne pas confondre ce test de transfert avec le lissage par lot pendant
l'entraînement du petit modèle. Aucun pas d'optimiseur sur SmolLM2.
