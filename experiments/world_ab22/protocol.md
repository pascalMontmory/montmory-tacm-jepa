# AB-22 · 18 décembre 2026 · Quoi acquérir et quand ?

Pilote exploratoire après AB-21. Douze graines inédites 221000 à 221011.
Même petit JEPA, SIGReg, tête auxiliaire simple 0,25, 300 pas Adam,
496 contextes d'apprentissage et 512 de test comme AB-21. Quatre vagues
de 16 cibles sur quatre blocs de 256 candidats distincts tirés sans remise.
Croiser deux sélections et cinq calendriers. Première sélection commune,
puis uniforme (16 premiers) ou incertitude (16 plus petits logits absolus).
Même flux non supervisé, même initialisation, mêmes candidats et bruit
par état dans les dix variantes de chaque graine. Les 64 états uniformes
et leurs cibles sont identiques entre calendriers. La perte auxiliaire
porte à chaque pas sur la moyenne des exemples déjà acquis.

Dates en nombre de pas terminés, acquisition avant la mise à jour suivante.
- bulk : les quatre vagues à 0. En actif la tête est encore aléatoire.
- even : 0,75,150,225.
- instant : première à 0, puis examen tous les 30 pas de 30 à 240.
  Si l'entropie croisée moyenne sur les exemples acquis est ≤ 0,50 nat,
  demander le bloc suivant. Au plus un bloc par examen.
- memory : exiger deux examens favorables consécutifs depuis la dernière
  acquisition. L'état binaire retient le dernier succès et revient à zéro
  après acquisition ou examen défavorable. État de contrôle markovien,
  conditionné par l'observation courante, le temps et le budget.
- replay : à sélection donnée, rejouer les dates memory de la graine
  suivante (cycle sur 12). Même distribution de dates, lien avec la
  trajectoire individuelle rompu. Ces paires partagent des calendriers.

Pour les deux politiques adaptatives, forcer les acquisitions si le nombre
d'examens restants, examen courant compris, égale les blocs manquants.
Ni test ni cibles non acquises dans les décisions. Aucune prétention
d'optimalité du seuil. La mémoire porte uniquement sur le moment de
l'acquisition. La sélection par marge est réactive.

Critère principal : précision attendue de la tête directe sur les 8192
entrées réservées au dernier pas, bruit intégré comme AB-20.
Quatre contrastes prévus, IC de Student appariés à 95 % avec Bonferroni :
1. even − bulk en uniforme (effet du calendrier à exemples identiques).
2. active − uniform sous even (effet de sélection à dates identiques).
3. memory − instant en uniforme (effet de la règle à deux examens).
4. Interaction (active − uniform sous even) − (active − uniform sous bulk).
Borne basse positive pour un signal exploratoire favorable. Comparaisons
avec replay descriptives seulement. Mesurer aussi dates, expositions
cumulées des étiquettes, nombre de consultations, activations forcées,
temps et MSE. Une date différente modifie aussi les répétitions par
étiquette, la composition des lots et l'état d'Adam. Ne pas interpréter
un effet de cette politique comme un mécanisme causal unique.
