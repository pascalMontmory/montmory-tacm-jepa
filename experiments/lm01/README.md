# LM-01 · Faut-il garder le même horizon de prédiction entre deux lots ?

**Décision du 19 décembre 2026.** Arrêt de la persistance fixe sur ce banc.
Le [protocole](protocol.md) a été écrit avant les entraînements, sans horodatage
externe. Cette étude porte sur un décodeur autorégressif indépendant de JEPA.

## Sources et hypothèse

[Gloeckle et al., §4.1, fig. 7](https://arxiv.org/pdf/2404.19737#page=6)
étudient notamment le rappel de noms en prédisant deux tokens.
[DeepSeek-V3, §2.2, éq. 21–24](https://arxiv.org/pdf/2412.19437#page=10)
emploie des modules séquentiels avec accès aux tokens intermédiaires.
Ici, trois projections linéaires lisent le même état causal, sans token futur.
Le transfert depuis [TACM](../../controllers/policy.py) consiste à remplacer
l'axe tiré par l'horizon auxiliaire. L'hypothèse est que conserver plus souvent
le même horizon facilite l'optimisation du tronc commun. Aucun argument de
nouveauté ni reproduction exacte de ces articles.

## Obligation mathématique et objection

Pour un lot et un état fixés, soient a et b les pertes à +2 et +4.
Si leurs probabilités conditionnelles sont p/40 et q/40, p+q=40 et p,q>0,
le tirage renvoie 20a/p ou 20b/q. Son espérance conditionnelle vaut
(a+b)/2. Le calcul s'applique aussi coordonnée par coordonnée au gradient
avec probabilités détachées. [Lean](Horizon.lean) vérifie l'identité
entière après multiplication par 40pq et le calcul numérique suivant.
[Journal de compilation](lean.log).

Même pour a=b=1, répéter avec probabilité 27/40 donne un second moment
400/351, contre 1 en tirage uniforme. La correction peut donc ajouter du
bruit. Lean ne certifie ni les flottants ni la trajectoire AdamW. En
particulier, une tête absente a un gradient manquant et AdamW saute son
actualisation. Comparer dense et tirage change aussi cette fréquence.

## Mesures

[40 essais](raw.csv), 409 600 prédictions principales par entraînement,
110 592 caractères cibles de test par modèle, fenêtres de test décalées
de 64, fin incomplète écartée. Alphabet de 65 caractères recensé sur
le fichier entier. Plus la perte est basse, mieux c'est.

| Méthode | Nats par caractère | Secondes moyennes |
|---|---:|---:|
| Prochain caractère | 2,434221 | 2,932 |
| Deux auxiliaires à chaque lot | 2,434053 | 3,601 |
| Tirage indépendant | 2,435769 | 3,228 |
| Persistance | 2,435826 | 3,293 |
| Alternance favorisée | 2,435839 | 3,299 |

Persistance moins indépendant, +0,000057 nat, IC apparié à 95 %
[−0,000894 ; +0,001008]. Trois gains sur huit. Les deux auxiliaires
systématiques battent la référence dans quatre paires sur huit.
Durées indicatives avec quatre processus CPU concurrents, hors évaluation.
Les graines quantifient la variabilité sur un unique découpage. Ce petit
décodeur ne permet aucune conclusion sur les LLM à grande échelle.

## Rejeu

Python 3.11.2 et [dépendances](../../requirements.txt), Lean 4.8.0.
Depuis ce dossier, le script vérifie l'empreinte du corpus téléchargé.

```bash
curl -fsSL https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt -o /tmp/tacm-lm01.txt
lean -DwarningAsError=true Horizon.lean
python check.py raw.csv
bash replay.sh /tmp/tacm-lm01.txt > /tmp/lm01-replay.csv
python check.py /tmp/lm01-replay.csv
```

[Contrôles](check.py) de causalité, décalages, probabilités et pondérations.
Rejeu séparé de la graine 101 identique pour les cinq pertes et comptages.
Relecture indépendante encore ouverte.

## Prochaine question

Un modèle apprend-il plus vite à rappeler un nom rare déjà rencontré ?
Sur un nouveau corpus, figer avant les essais des paires de passages avec
nom initial conservé ou remplacé, puis mesurer le gain de log-probabilité
du rappel à nombre de secondes égal. Comparer d'abord la référence,
une tête +2 et une repondération simple du prochain token aux répétitions.
Garder la perte globale comme garde-fou. Une amélioration identique après
remplacement affaiblirait l'explication par la mémoire du contexte.
