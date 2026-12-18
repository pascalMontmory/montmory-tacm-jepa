# Vérification Lean du 18 décembre 2026

Depuis la racine, avec Lean 4.8.0 dans PATH, fixer LEAN_PROJECT au chemin
absolu d'un projet Lake ayant mathlib compilée au commit indiqué dans
[audit.json](audit.json), disponible sous .lake/packages/mathlib. Lancer
`python3 evidence/lean-20261218/check.py` dans une copie pour conserver le reçu.

Chaque source sous experiments et mathematical_audit est compilée séparément
en .olean temporaire avec une commande #print axioms ajoutée pour chaque
déclaration theorem ou lemma reconnue en début de ligne. L'empreinte désigne
la source d'origine. Le contrôle utilise les conventions actuelles du dépôt,
sans prétendre analyser toute syntaxe Lean possible. Les versions cumulatives
reprennent des énoncés antérieurs. Les 74 occurrences correspondent à 63 noms
qualifiés distincts. Aucune conclusion sur les données expérimentales.
