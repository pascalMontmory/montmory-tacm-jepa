# Contrôle de stockage exploratoire après les mesures principales

Les index de fusion coûtent davantage que l'espace économisé par la
réduction du nombre de lignes. Conserver les lignes à plusieurs sorties
au format creux d'origine. Pour les lignes à successeur unique, utiliser
l'octet lui-même comme identifiant implicite de prototype et garder son
support sur quatre octets. Séparer les clés par profondeur et par type.
Écrire un flux binaire en mémoire, le relire et vérifier toutes les
clés et tous les comptes, sans sélectionner la méthode selon le test.
Inclure les tailles d'en-têtes et d'index dans cette mesure complémentaire.
