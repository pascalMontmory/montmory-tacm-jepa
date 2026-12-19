# LM-10 · Jusqu'où peut-on déplacer la sélection de LM-09 ?

La dernière couche peut calculer uniquement les requêtes des positions
supervisées. Elle doit garder accès aux clés et valeurs du contexte.
Sur SmolLM2-135M, le gain mesuré sur l'ensemble du passage avant et arrière
est de **2,53 %**, sous les 5 % fixés dans le [protocole](protocol.md).

## Le décodeur en Lean

[Decoder.lean](Decoder.lean) décrit le calcul en nombres réels, à poids
arbitraires, des embeddings jusqu'à la perte du token suivant. Les 30 blocs
ont 576 canaux, 9 têtes de requête et 3 groupes de clés et valeurs.
Pour une tête et une position t, les requêtes et clés sont projetées
après RMSNorm et tournées par RoPE à leurs positions d'origine.
La valeur est projetée sans rotation.

$$
p_t(j)=\frac{\exp(q_t^\top k_j/8)}{\sum_{i=0}^t \exp(q_t^\top k_i/8)},
\qquad A_t=\mathbb E_{j\sim p_t}[v_j],\quad 0\le j\le t.
$$

Le facteur 8 vaut la racine de la dimension 64. Chaque bloc concatène les
têtes, applique la projection de sortie et ajoute le résidu, puis ajoute
le résultat du MLP SwiGLU à 1 536 canaux après une seconde RMSNorm.
La projection finale partage la matrice des embeddings sur 49 152 tokens.

### Graphe du calcul pour les 128 dernières cibles

```mermaid
flowchart TD
  X["Blocs 1 à 29 · 512 positions"] --> N["RMSNorm"]
  N --> K["Clés avec RoPE et valeurs · 512"]
  N --> Q["Requêtes avec RoPE · 128"]
  K --> A["Attention causale · 128 sorties"]
  Q --> A
  X --> R["Résidus sélectionnés · 128"]
  R --> B["Projection, résidus et MLP"]
  A --> B
  B --> L["RMSNorm et tête LM-09 · 128"]
  L --> C["Perte du token suivant"]
  style K fill:#ffebbf,color:#443400
  style Q fill:#bcead9,color:#12352c
```

[Quatre graphes extraits de Lean](Graph.md) montrent les dépendances
entre définitions et théorèmes. Les 78 références relient 30 déclarations
sélectionnées, dont cinq de la [bibliothèque PRNG](https://github.com/pascalMontmory/lean-verified-research/tree/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG).

- **Sélection.** Chaque sortie est une fonction de sa requête et des
  sources visibles. Avec les sources et indices intacts, `selected_exact`
  découle de la définition. `selected_loss` transporte une perte moyenne
  par `expectation_map`, y compris si un indice est répété.
- **Causalité.** `row_causal`, `stack_causal` et `predict_causal` prouvent
  par induction que deux séquences identiques jusqu'à t donnent la même
  distribution à t. Le dernier token voit tout le préfixe. Il faut donc
  encore produire toutes les sources au bloc 29 pour ce masque.
- **Limite.** `visible_positive` prouve la stricte positivité du softmax
  réel sur les positions visibles. `drop_prefix_counterexample` illustre
  le risque avec deux scores égaux et des valeurs 0 et 2. La moyenne
  passe de 1 à 2 si on retire la première source.

## Mesure sur les 134 515 008 paramètres

Même checkpoint et premier extrait de 1342.txt que dans la série LM.
Une séquence de 512 tokens, sans cache, remplissage ni dropout. Le témoin
[LM-09](../lm09/) sélectionne déjà les 128 lignes avant la projection
sur le vocabulaire. Huit paires alternées après chauffe, CPU partagé,
quatre threads, float32. Les durées médianes excluent la mise à jour SGD.

| Calcul avant et arrière | Témoin | Sélection dans le bloc 30 | Baisse | Paires plus rapides |
|---|---:|---:|---:|---:|
| Dernier bloc isolé avec perte auxiliaire | 60,89 ms | 21,58 ms | 64,56 % | 8/8 |
| Modèle avec entropie croisée | 1,950 s | 1,901 s | 2,53 % | 7/8 |

Le bloc isolé utilise une moyenne de carrés après normalisation. Les
chronométrages sont exploratoires sur une machine partagée avec d'autres
calculs. Les gains de LM-09 et LM-10 ne s'additionnent pas.

| Variante | Écart absolu de perte | Erreur relative L2 du gradient global |
|---|---:|---:|
| 128 requêtes, 512 sources | 0 | 5,05 × 10⁻⁷ |
| 128 requêtes, 128 sources | 0,000405 | 18,98 % |

[Mesures par tenseur](results/gradients.csv) · [Temps bruts](results/timing.csv).
Les gradients et les contrôles sur indices irréguliers et tokens futurs
sont des tests PyTorch. La preuve Lean porte sur la fonction mathématique.
Cette expérience ne mesure ni convergence, ni qualité après entraînement, ni vitesse GPU.

## Ce que permet la variation totale

`value_stability` applique `expectation_tv_bound` de PRNG à une coordonnée
de valeur fixe dans [a,b]. Si la loi complète est le mélange de la loi
conservée et de la loi retirée avec masse retirée δ, `drop_bound` donne

$$
|\mathbb E_{\rm complet}v-\mathbb E_{\rm conservé}v|\le\delta(b-a).
$$

![Masse retirée par tête et longueur du préfixe](mass.svg)

Dans ce diagnostic exploratoire ajouté après les chronométrages, le premier
token concentre de 11,9 % à 78,9 % de l'attention médiane selon la tête.
Sur les 1 152 couples tête et requête, la médiane vaut 38,8 % pour le premier
token, 53,1 % pour les 128 premiers et 75,2 % pour les 384 premiers.
[Calcul](mass.py) et [résultats](results/mass.csv) utilisent des projections
float32 puis des scores float64. Les 221 184 inégalités sur les coordonnées
passent à 10⁻¹⁰ près. La masse seule ne mesure pas l'erreur effective.

La borne est locale. Elle suppose les valeurs fixées et la masse connue.
Une modification en amont change aussi les requêtes, clés et valeurs.
La contraction d'un noyau fixe ne se transporte donc pas automatiquement
aux 30 blocs. Une piste à tester serait de majorer la masse ignorée
avant de calculer tous les scores, puis de mesurer le coût de ce contrôle.

## Reproduction depuis ce dossier

```bash
python check.py results
python graph.py --check
bash verify.sh ../../../lean-verified-research/lean
```

Lean 4.8.0 et Mathlib déjà construite dans la bibliothèque sœur sont
nécessaires pour la troisième commande. [Journal et empreintes](lean.log).
Pour rejouer les mesures avec les fichiers de [LM-09](../lm09/) et
les [dépendances de LM-07](../lm07/requirements.txt), choisir un dossier neuf.

```bash
bash replay.sh /tmp/lm09-model /tmp/lm09-1342.txt /tmp/lm10-replay
```
