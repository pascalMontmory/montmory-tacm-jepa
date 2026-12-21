# MT · Apprentissage tensoriel spectral incrémental

Série autonome. Les programmes utilisent Python et NumPy, avec PyTorch pour MT-07 à MT-09 et SciPy pour MT-10 à MT-12. Ils ne chargent pas
les expériences LM ou JEPA. La première étude reprend la question de
couverture partielle envisagée sous le numéro LM-27.

| Étude | Question | État |
|---|---|---|
| [MT-01](mt01/) | Peut-on apprendre des relations sans gradient ? | Mesurée sur une relation finie |
| [MT-02](mt02/) | Peut-on retrouver une information manquante dans plusieurs directions ? | Mesurée sur deux relations à cinq états |
| [MT-03](mt03/) | Le rang peut-il évoluer automatiquement ? | Rang retrouvé sur sept tâches sans bruit, surestimé avec bruit |
| [MT-04](mt04/) | Peut-on apprendre continuellement sans oubli catastrophique ? | Sept tâches identifiées, 100 % avec 69 suffixes et 87,13 % avec 63 |
| [MT-05](mt05/) | Peut-on généraliser à des combinaisons jamais observées ? | 100 automates sur 100 à la profondeur quatre, sous hypothèse de composition |
| [MT-06](mt06/) | Peut-on apprendre du texte brut avec cette architecture ? | Quatre livres, meilleur que le bigramme, derrière le trigramme |
| [MT-07](mt07/) | Quel résultat sous un même plafond CPU ? | Transformer 2,581, spectral 2,693, variante JEPA 2,978 bits par octet |
| [MT-08](mt08/) | Le départ spectral accélère-t-il l’apprentissage ? | Critère manqué à 128 pas. À 512 pas, 2,566 bits par octet contre 2,544 avec le trigramme. |
| [MT-09](mt09/) | Le mélange adaptatif avec le spectral améliore-t-il le trigramme ? | À 512 pas, gain sur un livre sur quatre face au trigramme seul |
| [MT-10](mt10/) | Les contextes de mots apportent-ils un gain ? | Huit textes, faible avantage de la projection face aux mêmes clés, sans gain systématique face aux octets longs |
| [MT-11](mt11/) | Adapter les poids aux contextes disponibles ? | Gain sur huit textes face aux poids fixes. La projection ajoute 0,00092 bit par octet de gain. |
| [MT-12](mt12/) | Créer et réduire une mémoire prédictive sans vocabulaire ? | L’élagage économise 82,31 % de stockage. La fusion complète ajoute un surcoût. MT-11 reste plus précis. |
