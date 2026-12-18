# AB-07 · validation ciblée fixée le 18 décembre 2026 avant les tirages

Candidat unique issu d'AB-06 : max(U1,U2/8), sans ajustement.
Objectif limité au monde simulé. D=16 tourné, n=128, σ=0,35, cinq codes
utiles E2 E3 E3u E3r EX et trois déficients E1 E4 E3m. Estimer la puissance
sur E3m à taux nominal commun de 3,5 % (marge pour la limite de 6 % du
protocole 001). Comparaisons avec ridge linéaire, 5-NN et ridge quadratique
sur noyau (1+x·y/16)², régularisation 0,1. Ces trois sondes utilisent la
précision hors échantillon symétrique sur deux moitiés. Ajouter comme
concurrent le moment croisé du même noyau quadratique sur toutes les paires
distinctes. Il couvre linéaire et quadratique sans ajuster de sonde. Même
budget de labels, aucune affirmation de temps comparable.

Graines réservées 8300000 à 8301998 pour calibration et 8310000 à 8312047
pour test. Par méthode, minimum des 70es scores parmi 1999 pour chaque code
utile avec départage auxiliaire. Conditions de réussite conjointes : bornes
supérieures unilatérales de fausse alerte sous 6 % pour chacun des cinq
codes avec le candidat, et borne inférieure du gain de détection sur E3m
supérieure à 10 points contre chacun des quatre comparateurs. Risque
familial 5 % par Bonferroni sur 13 proportions binomiales exactes (5 taux
et 8 probabilités de discordances appariées, différence par soustraction).
Ces intervalles sont conditionnels aux calibrations réalisées. Ne pas
répéter après résultat. Étude de puissance statistique à étiquettes égales,
distincte des critères industriels du protocole 001. Même si la règle passe,
elle ne démontre ni nouveauté ni supériorité sur tous les modèles.
