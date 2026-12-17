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
