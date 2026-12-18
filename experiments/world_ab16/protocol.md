# AB-16 · Pilote CPU exploratoire du 18 décembre 2026

Question : la prédiction latente à un pas conserve-t-elle B₁ quand on
apprend aussi l'encodeur ? Un contraste temporel inspiré des diagnostics
TACM améliore-t-il sa lecture face à SIGReg et à une simple pénalité de
persistance ? Pas de revendication de nouveauté ni de confirmation.

Monde AB-01. Trois instants par épisode indépendant, deux bits A de
persistance 0,99 et deux bits B indépendants au pas suivant, persistants
à 0,9 à deux pas. Entrées ±1. Encodeur partagé 4→32→4 avec SiLU,
projection affine 4→4, prédicteur 4→32→4 avec SiLU. MSE entre prédiction
depuis Z0 et Z1, gradient des deux côtés. Aucune étiquette de tâche dans
la perte. 10 graines appariées 161000 à 161009. Adam 0,003, 300 pas,
128 épisodes frais par pas, CPU float32 mono-fil. Même initialisation,
mêmes épisodes, mêmes 16 directions normales normalisées par pas.

1. MSE seule.
2. MSE + 0,03 SIGReg sur Z0.
3. MSE + SADL du dépôt épinglé sur H0,Z0 (inclut le même SIGReg,
   pont pondéré 0,01, mode reference_excitation_free_energy).
4. SIGReg avec +0,5 C1.
5. SIGReg avec +0,5 (C1−C2), candidat temporel.

Cj est le cosinus entre les matrices Z0 et Zj centrées par colonne,
avec plancher numérique. C2 utilise un instant supplémentaire et un
a priori sur le délai. Comparer à 4 pour isoler cet apport. Le contrôle
et le candidat comptent aussi le terme prédictif.

Critère principal : précision de la sonde linéaire gelée sur H0 vers
B₁ à t+2, entrée bruitée (bruit gaussien de la sonde de 0,1 écart-type
global des représentations, plancher de l'échelle 0,001). Ajuster par
moindres carrés avec constante sur 2048 épisodes, tester sur 4096 autres.
Même sonde sans bruit et sur Z0, contrôle négatif B₁ à t+1, rétention
de A₁ courant, MSE prédictive, rang effectif entropique, dispersion,
norme du gradient, activation du pont et durée. Évaluer le dernier pas
sans sélection. IC de Student appariés 95 % descriptifs sur les graines.
Publier toutes les variantes. Aucune garantie hors de ce monde, aucun
usage de AB-15 comme règle d'arrêt sur ces représentations continues.
