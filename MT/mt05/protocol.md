# MT-05 · Plan du 21 décembre 2026 avant calcul

Tester la composition d'opérations jamais vues ensemble. Alphabet A, B,
X, Y. Une tâche est un automate à cinq états, départ zéro, réponse vraie
uniquement à l'état final zéro. Les symboles sont des permutations.
A est un cycle de longueur cinq, B une permutation uniforme. X et Y
sont tirées uniformément en rejetant les paires qui commutent ou qui
contiennent l'identité, A ou B. Graines 5100 à 5199. Aucun état et aucune
permutation communiqués au modèle. Seule la réponse binaire est visible.

Trois niveaux d'information. Aux profondeurs d = 2, 3 et 4, prendre comme
préfixes et suffixes tous les mots sur A et B de longueur au plus d.
Présenter leurs concaténations avec au milieu zéro ou un symbole parmi
A, B, X, Y. Dédupliquer les mots. Ni répétition de X ou Y ni présence
conjointe à l'apprentissage. Reprendre la factorisation de MT-03 avec
quatre transitions, seuil relatif 10⁻¹⁰ et décision à 0,5.

Tests communs aux profondeurs et aux tâches :

- 256 paires pXYs et pYXs où p et s parcourent les mots de longueur 4
  sur A et B. Mesurer aussi la fraction de paires dont les deux réponses
  sont exactes parmi celles qui changent avec l'ordre.
- 1 024 mots uniformes de longueur 32 avec au moins deux X et deux Y,
  tirage sans doublon avec la graine 5200. Compter aussi les vrais
  positifs et vrais négatifs pour repérer les effets de déséquilibre.

Succès si les 1 536 réponses sont toutes correctes pour un automate.
Critère principal, au moins 90 réussites sur 100 à d = 4. Contrôles :
prédiction toujours négative, réseau avec X et Y remplacés à l'inférence
par leur matrice moyenne, et même réseau à rang limité à trois.

Limite d'identification. Une seconde règle inverse le bit de réponse
si les deux symboles spéciaux apparaissent et si X apparaît en premier.
Vérifier l'égalité de toutes les étiquettes d'apprentissage et compter
les divergences au test, sans réentraîner. Le changement de règle sert
à tester l'hypothèse de composition, sans modifier le critère principal.
