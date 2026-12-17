# Audit préalable

Pour une direction unitaire a, soit c(t) la moyenne de exp(itXa), φ=exp(−t²/2).
SIGReg moyenne sur les directions N Σ w |c−φ|², t=0:3/16:3,
w=2(3/16)φ, poids extrêmes divisés par deux. Version MINIMAL, un lot,
sans réduction distribuée. Sous N(0,I) iid, E|c−φ|²=(1−φ²)/N par indépendance.
Pour N(μ,Σ), remplacer le numérateur par 1−|ψ|² et ajouter |ψ−φ|²
hors fraction, ψ=exp(it aᵀμ−t² aᵀΣa/2). Toute perturbation dans le noyau
des directions fixes est invisible. À X=0 le gradient est nul par parité.
Ces identités ne démontrent aucune qualité sémantique.

## SADL, algorithme 1 et code
H avant projecteur, Z après. Alignement B,T puis covariance centrée C divisée par BT.
E(U)=log det(I+9C/max(mean(U²),ε))/(d log 10).
R est la covariance croisée blanchie par Cholesky des deux covariances avec
ridge 0,001 max(trace(C)/d,ε) différentiable. T=log det(I+9RRᵀ)/(min(dH,dZ) log 10).
Offre k=min(E(H),T). Demande q=√(clip(1−D(Z)/D(0),0,1) E(Z)).
S=[log(q+ε)−log(k+ε)]₊², ε=10⁻⁶. D reste différentiable séparément.
La branche S détache Z et q. Poids 0,03 D et 0,01 S. Pas de mémoire des anomalies.
Le code reference_excitation_free_energy omet ε dans les deux facteurs
du produit contrairement à l'algorithme 1. Donc à Z=0, q=0 et S=0.
Le cache de D(0) suppose une échelle constante, notamment la taille du lot.
La normalisation centrée rend Z invariant à une translation commune de H
alors que E(H) décroît avec une grande translation. C'est un test de mécanisme.

## Montmory
[Contrat](https://github.com/pascalMontmory/montmory-prng-research/blob/fa3ab8758d651792570ddc20f3f9a927679e343f/docs/en/contract.md)
3R, avance avant sortie modulo 2⁶⁴, voie floor(i/4096) mod 2048 et indice absolu.
Pas impair donc période entière de l'état par coprimalité. Feistel inversible,
mélangeur final non injectif. Ni uniformité exacte ni indépendance déduites.
Le TACM corrigé (2048 graines, six fonctions, 54 comparaisons) ne démontre
aucun avantage MSE. Calibration initiale échouée, extension documentée.
Aucune chaîne adoptée dans les optimisations confirmées. La nouvelle perte de
moments est une inspiration, sans équivalence au banc historique.
C, Python et lane_words JAX servent d'oracles externes. Les stratégies SIMD CPU,
Metal, Pallas tuilé, Sobol32 et fusion dropout sont des pistes distinctes.
Le gain dropout face à sa propre version JAX ne se transpose ni à Threefry
ni à JEPA. Diffusion et flow matching restent des pilotes applicatifs dans
ce corpus. Aucun code historique redistribué.

## Variable de contrôle et preuve
[Couverture historique partielle des 317 énoncés](https://github.com/pascalMontmory/lean-verified-research/blob/main/docs/tacm-coverage.md)
et [conditions de gain](https://github.com/pascalMontmory/lean-verified-research/blob/main/docs/monte-carlo-controls.md).
Pour m moyenne du lot, E aaᵀ=I/d donne E(aᵀm)²=||m||²/d par bilinéarité.
On retire N b ((aᵀm)²−||m||²/d), b=Σw t²φ². Ce coefficient vient de
2(1−cos(t aᵀm))≈t²(aᵀm)² pour une gaussienne translatée. Le centrage
reste exact pour tout coefficient fixé conditionnellement au lot, y compris
après division de b par max(1,||m||²). La correction ainsi bornée a une
valeur absolue au plus Nb, car les deux termes sont entre 0 et ||m||².
Le score corrigé peut être négatif. Aucune preuve de positivité ou de gain.
Sur Student t3 continu, conditionner toutes les entrées sauf une laisse un
polynôme quadratique dont le terme dominant est presque sûrement non nul
pour des directions sphériques iid en dimension >1. Son carré a une intégrale
infinie (densité asymptotique en |x|⁻⁴), même après ajout de SIGReg borné.
Les simulations flottantes finies ne révèlent pas nécessairement cette divergence.

[Control.lean](Control.lean) vérifie la somme pondérée finie sous l'identité de
moment supposée et l'inactivité de S pour 0≤q≤k et ε positif. Il ne prouve
ni l'isotropie du PRNG, ni le calcul des capacités, ni le modèle continu.
Vérifié avec Lean 4.8.0, mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac,
via `lake env lean /chemin/vers/Control.lean` dans ce projet mathlib compilé.
Voir [axiomes](../evidence/lean.log).

## Mémoire
À lot fixé, P(i,j)=0,35 δᵢⱼ+0,65 pⱼ. Pour p strictement positif, chaîne
irréductible apériodique, π=p car πP=0,35π+0,65p. Par récurrence,
TV après t transitions ≤0,35ᵗ (sous 1% dès 5). Pour toute observable fixe
non constante à stationnarité, corrélation au retard t égale à 0,35ᵗ.
ESS asymptotique ≈0,4815 K. L'initialisation utilise p. Le poids
1/(d P(i,j)) ramène conditionnellement à la moyenne des axes par sommation.
Cette cible diffère de la sphère. Le bandit et le filtre temporel changent
de loi avec les observations, cet argument stationnaire ne s'y applique pas.
