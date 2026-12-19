# LM-10 · protocole avant mesure

Reprendre SmolLM2-135M, le modèle et les données de LM-09. Question,
jusqu'où déplacer la sélection des lignes vers l'intérieur du décodeur ?
Cas d'une séquence de 512 tokens, sans remplissage ni cache ni dropout,
128 dernières cibles actives. Comparer au témoin LM-09 select, qui
projette déjà sur le vocabulaire les seules lignes supervisées.

Ne changer que le dernier bloc. Calculer toutes les clés et valeurs,
mais limiter requêtes, sortie d'attention, résidus, MLP et normalisation
finale aux positions demandées. Conserver indices RoPE et masque causal
d'origine. Contrôle négatif, supprimer également les sources du préfixe.

Même checkpoint float32, quatre threads CPU. Contrôler à paramètres fixes
la perte (écart maximal 1e-5) et l'erreur relative globale de gradient
(seuil 1e-4) sur les 134 515 008 paramètres. Vérifier également un masque
irrégulier et la non-dépendance aux tokens futurs. Mesurer séparément le
dernier bloc et le passage complet avant et arrière, sans optimiseur.
Après une chauffe, huit paires alternées AB/BA sur les mêmes données.
Rapporter les médianes et le nombre de gains. Retenir un gain pratique
sur le modèle entier si le temps médian baisse d'au moins 5 % et que les
deux contrôles numériques passent. Mesures exploratoires sur CPU partagé.
