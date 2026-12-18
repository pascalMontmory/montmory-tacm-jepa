# AB-06 · 18 décembre 2026 · extension exploratoire

Après la chute de puissance de la méthode par axe sous rotation, tester deux
U-statistiques sans diagonale sur les 128 exemples, d=16 et σ=0,35.
U1 = moyenne de YᵢYⱼ⟨Zᵢ,Zⱼ⟩ sur i≠j, U2 remplace le produit scalaire par
son carré. Les deux sont invariantes par rotation. Contrôle difficile EX =
(A₁,A₁ B₁), de même loi marginale que E1. Il encode B₁ par produit, donc
E[YZ]=0. Critère secondaire, score max(U1,U2/8), normalisation heuristique
fixée avant les nouveaux tirages. Comparer à ridge et au maximum linéaire
par axe sur deux moitiés, dans le repère tourné. Même budget de labels.
Seuils AB-04 sur les quatre codes utiles initiaux. Reporter aussi la variante
calibrée avec EX ajouté à la famille utile. Ne pas traiter les rejets EX
hors calibration comme une garantie de type I. Codes déficients inchangés.
Graines 8600000+ pour 399 calibrations, 8700000+ pour 512 répétitions de test.
Aucune sélection confirmatoire. Les expériences AB-04 à AB-06 réservent
le bloc 8300000–8399999 pour confirmation ultérieure.
