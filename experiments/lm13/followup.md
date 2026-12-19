# Vérification exploratoire définie après LM-13 et avant les nouveaux extraits

La recherche sur les quatre premiers extraits donne des groupes de 2 pour
la tête 3 et 4 pour la tête 4 (indices depuis zéro). Conserver ce choix
sans réajustement sur les 512 tokens suivants de chaque segment LM-08.
Calculer tous les scores et toutes les masses, et limiter réellement les
produits des poids par les valeurs du préfixe aux premières requêtes des
groupes pour ces deux têtes. Contrôler les mêmes seuils de 1 % par extrait
et 5 % par tête. Même ouvrage, passage adjacent, généralisation limitée.
