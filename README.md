# Famille Sarfati–Benichou

Arbre d’ascendance en français, fiches biographiques et actes d’état civil. Le site est entièrement statique. Il s’ouvre depuis `docs/index.html` et se publie sur GitHub Pages depuis `main` et `/docs`.

[Consulter l’arbre familial](https://rapsar.github.io/sarfati-benichou/)

Pour régénérer les pages avec Python, utiliser le dossier de recherche privé et, lorsqu’ils sont disponibles, les catalogues municipaux des ANOM.

```sh
python3 build_site.py --research /chemin/vers/genealogy --catalogues /chemin/vers/catalogues
```

Le générateur utilise PyYAML ou le système Ruby. `pedigrees.py` contient les positions relues, les rapprochements signalés et la liste des fratries historiques retenues. `docs/` est entièrement généré. Les numérisations identiques ne sont copiées qu’une fois et leurs empreintes sont vérifiées à chaque génération.

Le dépôt de recherche reste une entrée locale. Le site publie les actes retenus et leur transcription française, avec des liens d’archive dont le libellé distingue un registre ou une vue à vérifier. La descendance de Salomon et Adrienne est représentée par deux nombres.
