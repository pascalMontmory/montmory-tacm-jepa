# Vérification du chronomètre

La première série complète est conservée dans initial/. Le contrôle a
détecté pour la graine 803 dense un franchissement de 2,164 microsecondes
entre la lecture de fin du pas précédent et la lecture suivante avant le
dernier pas. Le code avait encore lancé un pas. Les 48 entraînements sont
donc rejoués, sans changement de paramètre, avec une seule lecture de frontière
qui sert à terminer le pas et à autoriser le suivant. Le critère de décision
reste celui du protocole et porte sur le rejeu complet. Le coût inclut
l'itération de boucle et le dernier pas entier. Les deux séries restent
accessibles pour contrôler la sensibilité aux fluctuations de durée.
