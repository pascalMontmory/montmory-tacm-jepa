# Montmory TACM-JEPA

[English](README.en.md) · [Audit mathématique](mathematical_audit/) · [Littérature](literature/) · [Protocoles](protocols/) · [Données](results/) · [Reproduction](README.en.md#reproduce)

## LM-01 à LM-26 · Entraîner un modèle de langage hors JEPA

Les six premiers essais utilisent un petit Transformer par caractère.
LM-07 et LM-08 évaluent SmolLM2-135M gelé sur huit ouvrages.
[LM-09](experiments/lm09/) mesure le coût de pas SGD réels sur les
134,5 millions de paramètres et compare les gradients de la tête de sortie.

| Étude | Question | Résultat |
|---|---|---|
| [LM-01](experiments/lm01/) | Garder le même horizon auxiliaire entre lots ? | Trois gains sur huit face au tirage indépendant sur Shakespeare. |
| [LM-02](experiments/lm02/) | Quel poids donner aux fréquences locales ? | Le poids calculé bat 0,9 sur *Fantine* et perd sur Shakespeare pendant l'entraînement. |
| [LM-03](experiments/lm03/) | Répartir les fenêtres par rareté dans les lots ? | Bruit estimé plus faible à 200 pas, gain final incertain. |
| [LM-04](experiments/lm04/) | Réduire les cibles de 25 % grâce aux quotas ? | Les 16 diagnostics gardent le partage égal. La perte dépasse la marge fixée sur les deux textes. |
| [LM-05](experiments/lm05/) | Une fenêtre peut-elle remplacer sa voisine ? | Les histogrammes battent le tirage de douze fenêtres sur 9 des 192 lots pour la précision du gradient. |
| [LM-06](experiments/lm06/) | Ajuster le poids des fréquences selon le contexte ? | Gain face au poids fixe dans 32 paires sur 32. La correction après entraînement en retrouve la majeure partie. |
| [LM-07](experiments/lm07/) | Peut-on adapter un modèle gelé au livre en cours ? | Le poids adaptatif échoue au critère principal. Le mélange simple bat le modèle brut sur les quatre textes. |
| [LM-08](experiments/lm08/) | Une mémoire en ligne aide-t-elle avec un contexte plus long ? | Avec 2 048 tokens, trois gains sur quatre face au modèle brut. La légère perte sur Holmes fait échouer le critère. |
| [LM-08 · langues](experiments/lm08/aligned/) | À contenu aligné, le gain dépend-il de la langue ? | Gain plus fort en français sur les dix paires aux indications de langue cohérentes. |
| [LM-09](experiments/lm09/) | Éviter les scores sans cible dans la perte ? | Sur CPU, la sélection accélère le pas complet avec 128 cibles sur 512. |
| [LM-10](experiments/lm10/) | Quelles requêtes du Transformer peut-on éviter ? | [Décodeur Lean](experiments/lm10/Decoder.lean) et [graphes](experiments/lm10/Graph.md). Gain CPU global de 2,53 %, sous le seuil de 5 %. |
| [LM-11](experiments/lm11/) | Peut-on éviter les scores à partir des extrêmes des clés ? | Aucun bloc écarté malgré 39,93 % de scores théoriquement supprimables après calcul dense à 1 % de masse. |
| [LM-12](experiments/lm12/) | Les corrélations entre canaux améliorent-elles le filtrage ? | À 1 % de masse, 15,90 % des scores écartés au rang 48. Le filtre coûte davantage que les produits économisés. |
| [LM-13](experiments/lm13/) | Peut-on partager les valeurs entre requêtes ? | Deux têtes sélectionnées, 5,45 % de produits QK et AV évités, moins de 1 % d’erreur sur quatre passages adjacents. |
| [LM-14](experiments/lm14/) | Le partage préserve-t-il les gradients ? | LM-13 passe sur quatre extraits. Le cumul de 35 têtes dépasse les seuils de perte ou de gradient. |
| [LM-15](experiments/lm15/) | Peut-on alléger les MLP et la rétropropagation ? | Le classement par moments améliore le choix des canaux. Les quatre variantes dépassent 1 % d’erreur de gradient. |
| [LM-16 à LM-20](experiments/lm16-20/) | Apprendre davantage en 256 mises à jour ? | 112 entraînements. LM-16 améliore 16 paires sur 16, avec un gain inférieur au seuil pratique. |
| [LM-21](experiments/lm21/) | Réduire la variance du gradient de sortie sans biais ? | Gain précoce sur le petit Transformer à poids partagés, perdu à 1 024 pas. Variance réduite sur SmolLM2 à poids fixes. |
| [LM-22](experiments/lm22/) | Adapter la correction ou la diminuer progressivement ? | À 1 024 pas, 13 victoires sur 16 face au dense et 8 sur 16 face au fixe pour le poids adaptatif. |
| [LM-23](experiments/lm23/) | Que reste-t-il à temps CPU égal ? | À quatre secondes, 10 victoires sur 16 pour chaque correction. Critères non atteints. |
| [LM-24](experiments/lm24/) | Que donne un ajustement complet de SmolLM2 ? | Après douze mises à jour, la correction gagne deux paires sur quatre. |
| [LM-25](experiments/lm25/) | La mémoire aide-t-elle le classement contrastif ? | Sur 100 calculs, 78 résultats justes en hybride, 80 en brut et 81 avec contraste ou témoin neutre. |
| [LM-26](experiments/lm26/) | Apprendre un tenseur récurrent sans gradient ? | Modulo cinq, 3 328 réussites sur 3 328 par factorisation. Adam avec erreur quadratique égale ce résultat. |

Depuis la racine, `bash experiments/check_lm.sh` vérifie les empreintes des
sources Lean locales et recalcule les statistiques sans réentraînement.
Chaque dossier fournit son protocole, ses données et les instructions de
compilation et de rejeu. [Journal de recherche](RESEARCH.md).

## AB-20 à AB-22 · Quelles cibles acquérir et quand ?

Sur un petit JEPA, 512 contextes sont réservés au test à chaque graine. Les politiques reçoivent au plus 64 cibles futures. Le bit utile reste visible en entrée.

- [AB-20](experiments/world_ab20/) — En sélection active, la supervision simple atteint 85,58 % contre 83,38 % pour le seuil Anchor.
- [AB-21](experiments/world_ab21/) — Réserver 16 cibles au diagnostic donne 82,38 %, contre 84,87 % pour l'apprentissage direct sur les 64.
- [AB-22](experiments/world_ab22/) — Étaler les mêmes cibles uniformes apporte 1,29 point en moyenne. L'effet du calendrier reste incertain. La sélection active au départ utilise une tête non entraînée.

Les graines changent entre campagnes. Lean vérifie [la précision attendue](experiments/world_ab20/Transfer.lean), [l'alignement](experiments/world_ab21/Alignment.lean) et [le budget](experiments/world_ab22/Budget.lean). [Extension sur les paires disjointes](mathematical_audit/paired_audit/2026-12-18-appariement/). Les scores proviennent des expériences CPU.

## AB-18 et AB-19 · Quatre directions et quelques cibles futures

- [AB-18 · 96 entraînements](experiments/world_ab18/) — Les deux méthodes à deux délais atteignent 100 % sur A et 89,94 % sur B. La supériorité du contrôle spectral reste incertaine.
- [AB-19 · 84 entraînements](experiments/world_ab19/) — Avec 64 épisodes étiquetés, TACM-Anchor atteint 99,03 % sur A et 90,03 % sur B. La tête auxiliaire simple atteint aussi les deux objectifs. Les entrées ne prennent que 16 valeurs.
- [Preuves Lean AB-16 à AB-19](mathematical_audit/learned/) — Une pénalité Anchor nulle peut coexister avec 37,5 % d'erreurs sur la banque. [Reçu des 16 fichiers](evidence/lean-ab19/audit.json) · [Extension sur les paires proches](mathematical_audit/paired_audit/2026-12-18-proximite/)

Les contrôles Lean portent sur des propriétés mathématiques. Les entraînements et intervalles de confiance relèvent des contrôles Python.

## AB-16 et AB-17 · Un petit JEPA apprend-il les deux facteurs ?

**Aucune des huit méthodes d'AB-17 n'atteint simultanément 98 % sur A courant et 90 % sur B futur.** Les résultats concernent des sondes linéaires sur un monde synthétique et des modèles entraînés sur CPU.

- [AB-16 · 50 entraînements](experiments/world_ab16/) — Le contraste à deux pas atteint 90,06 % sur B, à égalité avec la pénalité à un pas. Les deux dégradent la lecture de A face à SIGReg.
- [AB-17 · 96 entraînements](experiments/world_ab17/) — Le contrôle à mémoire exponentielle atteint 97,31 % sur A et 83,45 % sur B. Son avantage face au contrôle instantané reste incertain.

Les deux campagnes utilisent des graines distinctes. Les dossiers incluent poids, traces et scripts de vérification. Les résultats d'apprentissage sont expérimentaux.

## AB-10 à AB-15 · Que peut vérifier un auditeur ?

**Deux encodeurs peuvent répondre de façon statistiquement indiscernable aux commandes tout en permettant de prédire une cible future avec 90 % et 50 % de précision.** Ce contre-exemple porte sur un monde synthétique à commandes relatives. Aucun modèle JEPA appris n'est évalué ici.

| Étude | Résultat et condition |
|---|---|
| [AB-10 et AB-11](experiments/world_ab10/) | L'abstention ne suffit pas hors calibration. Répéter un contexte change la détection. |
| [AB-12](mathematical_audit/passive/) | Avec 512 observations passives, 2²⁴ contextes uniformes et 5 % de fausses alertes au maximum pour chaque règle utile, la détection du défaut est plafonnée à 5,2496 %. |
| [AB-13](mathematical_audit/active/) | Dans le modèle apparié, 256 paires donnent 94,10 % de détection sous un plafond conditionnel de dérive de 20 %. |
| [AB-14](mathematical_audit/semantic/) | Une remise à zéro à clé stable ou des cibles différées lèvent l'ambiguïté entre les deux encodeurs. |
| [AB-15](mathematical_audit/sequential/) | L'arrêt certain conserve chaque verdict. Sur 17 étiquettes possibles, il en utilise en moyenne 14,36 pour le code utile et 12,30 pour le code masqué. |

[Compilation Lean de 15 fichiers](evidence/lean-ab15/audit.json) · [Audit adaptatif par tickets](mathematical_audit/paired_audit/2026-12-18-tickets/) · [Extension sur les collisions, vérifiée séparément](mathematical_audit/paired_audit/2026-12-18-collisions/)

Les preuves portent sur les énoncés formalisés. Les tables numériques sont vérifiées séparément en Python. Les budgets et hypothèses varient entre études.

## AB-04 à AB-09 · Quand une alerte est-elle fiable ?

**Le diagnostic cubique détecte 87,89 % des lots dépourvus du signal recherché. Il signale aussi à tort 87,65 % des lots où quatre facteurs portent ce signal.** Les tests utilisent des représentations synthétiques fixes et des étiquettes futures. Une alerte seule ne justifie donc pas de corriger un encodeur.

| Validation | Lots défaillants détectés sur 2 048 | Comparateur sur les mêmes lots |
|---|---:|---:|
| [AB-07 · Bruit et rotation](experiments/world_ab04/) | 1 015 avec deux moments | 392 avec le meilleur comparateur testé |
| [AB-09 · Parité](experiments/world_ab08/) | 1 800 avec le cubique sans trace | 1 227 avec le cubique brut |

Les lots contiennent 128 exemples pour AB-07 et 256 pour AB-09. Les codes et les seuils diffèrent entre campagnes. Les gains se lisent sur chaque ligne.

[Revue AB-07](experiments/world_ab04/review07.md) · [Revue AB-09](experiments/world_ab08/review.md) · [Preuves Lean sur la parité](experiments/world_ab08/Parity.lean) · [Audit par blocs](mathematical_audit/paired_audit/2026-12-18-blocs/) · [Journal de recherche](RESEARCH.md)

## Monde AB · 18 décembre 2026

**Le code qui prédit le mieux le pas suivant peut perdre une information utile deux pas plus tard.** Sur 256 répétitions, le code A seul obtient une erreur de prédiction de 0,0374 et réussit la tâche future dans 49,91 % des cas. Le code E3 qui conserve A et B atteint 89,88 % malgré une erreur de 0,2322. Ajouter SIGReg inverse ce classement pour E3, mais pas pour un autre codage injectif des mêmes variables.

Dans une variante à masque constant, deux codes ont la même loi sur tout historique latent et des précisions optimales de 90 % et 50 %. Le diagnostic conditionnel utilise des étiquettes futures et des probabilités connues. Il reste à le tester sur des représentations apprises.

[Étude et reproduction](experiments/world_ab/) · [Données](experiments/world_ab/raw.csv) · [Revue indépendante](experiments/world_ab/review.md) · [Lemmes Lean](experiments/world_ab/World.lean) · [Audit adaptatif sans remise](mathematical_audit/paired_audit/2026-12-18-sans-remise/)

## Premier bilan CPU · 17 décembre 2026

La piste la plus utile est une variable
de contrôle centrée qui exploite la moyenne du lot. La mémoire markovienne
n'a pas démontré de gain. Aucun réseau JEPA entraîné ici, aucune conclusion
sémantique ou industrielle.

## Quel mécanisme avertit le plus tôt ?

Sur 100 trajectoires où une composante commune augmente dans H et disparaît
après standardisation dans Z, voici les alertes cumulées. Seuils calibrés sur
199 trajectoires saines, niveau nominal de 5 % pour les dix pas ensemble.

| Diagnostic | Au pas 6 | Au pas 9 | Fausses alertes finales sur 100 |
|---|---:|---:|---:|
| Fraction d'énergie centrée | 73 | 100 | 4 |
| SADL complet, terme supplémentaire | 39 | 100 | 7 |
| Moments inspirés de TACM | 14 | 90 | 9 |
| Moyenne mobile des moments | 23 | 100 | 8 |
| Filtre markovien | 15 | 99 | 6 |
| SIGReg sur Z | 5 | 5 | 5 |

Le diagnostic simple détecte cette translation plus tôt. En revanche, quand
on permute les correspondances H/Z, SADL complet détecte 100 cas sur 100,
contre 7 pour sa variante excitation seule. Sur une contraction de Z, SIGReg
détecte 100 cas et la pénalité supplémentaire SADL un seul. Ce sont des
défauts construits, distincts d'un effondrement réel en entraînement.
[Trajectoires](results/trajectory.csv) · [Intervalles](results/alarms.csv) · [Précocité](results/early.csv)

Sur matrices décalées, après 50 mises à jour, la médiane de l'erreur de
distance entre paires vaut 1,969 avec SIGReg + SADL, 0,320 en ajoutant
les moments et 0,174 avec SIGReg + moments. La boucle markovienne donne
également 0,320. Sur le défaut partiel, le terme radial fait mieux pour
cette métrique. Aucun des huit objectifs ne quitte la matrice exactement
nulle. [Résultats sur 20 graines](results/recovery.csv)

## Ce que Lean a permis de tester

La moyenne des projections au carré a une espérance connue sous isotropie.
On retire la fluctuation autour de cette espérance. [Deux lemmes Lean](mathematical_audit/Control.lean)
vérifient le centrage conditionnel sous une identité de moment et l'inactivité
de la pénalité SADL lorsque l'offre suffit. Les 317 énoncés historiques ne
couvrent qu'une partie de TACM. La réduction d'erreur reste expérimentale.

Sur 2 048 lots neufs par loi, N=64, d=16, K=8, PCG64, on estime le gain
relatif d'erreur quadratique sur l'intégrale sphérique. Les bornes basses
bootstrap unilatérales à 98,75 % suivent le [protocole 002](protocols/002.md).

| Loi | Gain estimé | Borne basse |
|---|---:|---:|
| Gaussienne saine | 45,4 % | 36,7 % |
| Translation | 86,7 % | 77,7 % |
| Échelle sur un axe | 31,1 % | 23,6 % |
| Student à 3 degrés de liberté | 11,4 % observés | −2,1 % non interprétable |

**Échec sur Student.** Le contrôle initial peut avoir une erreur quadratique
infinie pour cette loi continue. Une version bornée conserve le centrage
et limite ce risque. [Recalcul complexe indépendant](results/recompute.log)

### Pilote exploratoire à temps CPU proche

Comparaison appariée de deux implémentations NumPy, calibration distincte
sur 999 lots, 500 essais par ligne, même générateur PCG64.

| Mesure | SIGReg 16 directions | Contrôle borné 15 directions |
|---|---:|---:|
| Temps médian | 422 µs | 424 µs |
| Faux positifs | 4,8 % | 5,0 % |
| Translation détectée | 91,0 % | 98,6 % |
| Échelle détectée | 41,2 % | 45,6 % |
| Queues lourdes détectées | 41,6 % | 48,6 % |

[Intervalles à 95 % conditionnels aux seuils](evidence/budget.log) · [Observations](results/budget.csv).
Ces résultats ne satisfont pas à eux seuls les objectifs de 30 % de projections
en moins ou de 10 points de puissance supplémentaire.

## Tableau de bord

| Hypothèse | État | Périmètre |
|---|---|---|
| H1 Montmory | Inconclusive | 1 600 vecteurs concordants, équivalence statistique et coût non établis |
| H2 Géométrie | En cours | QR réduit la RMSE sur les trois lots fixes. Le contrôle centré mérite un test de gradients |
| H3 Diagnostics | En cours | Gradients vérifiés, limites au collapse total |
| H4 Mémoire | Inconclusive | 87 détections contre 96 sans mémoire sur un défaut d'échelle, faux positifs 8 contre 1 |
| H5 Hybride | Inconclusive | Résultats dépendants de la métrique et du défaut |
| H6 TPU | Non testée | Pallas interprété sur CPU uniquement |
| H7 Sémantique | Non testée | Aucun entraînement de réseau |

[Revue SADL indépendante](evidence/review.md) · [Contrôle des 710 taux et 45 RMSE](evidence/independent.md) · [Méthodes et limites](docs/methods.md).
Le résultat publié 5/10 contre 0/10 concerne LeWM, quatre tâches et Flash.
Nous avons vérifié le calcul de la perte et ses gradients, sans réentraîner ces modèles.
Aucun pilot.py identifié dans les sources examinées. La prochaine étape est de
mesurer l'erreur de gradient par seconde face à QR et SADL avant toute intégration.
