# Principales étapes et interrogations

## 1. Compréhension de la consigne

Récupérer, à partir du dépôt Passerelle, les stats des contributions (qui commit, et à quelle heure), et produire (pour une période donnée ?), pour chaque contributeur-rice, le taux de commits qui ont eu lieu avant 8 h, après 20 h, et durant le weekend.

## 2. Nommage

La consigne m'évoque le fait de prendre soin de la santé d'un groupe de développeurs-euses, comme on vérifie les _constantes biologiques_ d'un organisme. En anglais, ça donne les "vital signs", d'où le choix de `Signs`.

## 3. Récupération des données

Différents scénarios possibles pour récupérer/interroger les données du dépôt : soit via l'API de Gitea, soit avec GitPython, soit en invoquant directement les commandes git via `subprocess`.

L'API de Gitea aurait permis de ne pas avoir à rapatrier les données localement, mais d'une part ça rend le script dépendant de Gitea, d'autre part le "_endpoint_" des commits limite à 50 le nombre de commits par appel. Cela aurait donc signifié faire plus plus de 90 requêtes pour un dépôt de ~4600 commits => j'abandonne cette piste.

Entre GitPython et subprocess, j'opte naturellement pour GitPython. Cela ajoute certes une dépendance, mais cela permet de profiter de la surcouche plutôt que d'avoir à recoder les échanges avec git, parser les dates, etc. La library GitPython semble largement utilisée (donc fiable a priori), et je suis plutôt partisan d'utiliser les briques existantes. Maintenant je prie pour que ça ne soit pas éliminatoire!

## 4. Unicité du nom des contributeurs

Problème : en lançant les premiers tests sur les données de Passerelle, on voit que certains développeurs-euses contribuent avec des noms qui varient légèrement (avec ou sans majuscules, avec ou sans accent... Ex: Thomas NOEL/Thomas NOËL), et avec différentes adresses email.

Solution : python-slugify.

Pour réduire le risque de données éparpillées sur plusieurs comptes similaires, [je "slugifie" le nom et l'utilise comme un "id"](https://github.com/souen/signs/commit/04bac57d2d508955785ca6ea12c9a15869586bbe). Il reste quelques cas non couverts (Serghei/Serghei Mihai, Agate/Agate Berriot), mais le nombre des commits concernés est limité.

## 5. Fuseaux horaires

Au moment de vérifier si un commit est hors horaires, il faut s'assurer que l'heure avec laquelle on effectue le test est localisée, i.e. dans la timezone du contributeur. Après vérification, tous les commits de Passerelle ont bien une timezone renseignée (il y a juste 4 commits* qui n'ont aucun décalage horaire, mais leur nombre semble négligeable).

\*`'1d2d3e485ab031aec8b105962bc70e5dc35f203b, 73397c52ab28042d8363cd3e65722116fba71f2b, 94b49948b805ef8078d9455bb9abd95c0d7744af, 47c9c78c94a39d3bd4c2fcedf55209baaee51a10'`

Amélioration possible : afin de rendre le script plus robuste, on pourrait ajouter un check dans le script [ici](https://github.com/souen/signs/blob/main/check_burnout_signs.py#L17-L20) : si aucune timezone n'est renseignée, lever une erreur ?

## 6. Contributeurs-rices occasionnels-les

Afin de ne pas avoir à comparer des taux de commits de contributeurs-rices occasionnels-les (n'ayant que quelques commits à leur actif) avec les taux des contributeurs-rices réguliers-ères et ainsi rendre le résultat plus pertinent et allégé, j'introduis [un seuil minimal de commits par contributeur-rice, en-dessous duquel il/elle ne sera pas retenu-e dans l'analyse finale](https://github.com/souen/signs/blob/main/check_burnout_signs.py#L78-L79).

## 7. `dataclass` plutôt que `defaultdict`

Dans une première version, l'objet qui permettait de stocker les données d'un committer (nombre total des commits, nombre des commits hors horaires) était un `defaultdict`. [L'utilisation d'une `dataclass`](https://github.com/souen/signs/commit/cab91c16c3f54e81d880644e699ab08d4ba8a39a) permet de ranger un petit bout de logique –le calcul du taux de commit hors horaires– plutôt que d'avoir à reboucler sur l'ensemble des dictionnaires pour y placer cette nouvelle donnée. J'ai trouvé la manipulation d'une `dataclass` plus élégante qu'avec des clés de dictionnaires.

On pourrait utiliser une `@cached_property` pour la méthode [`rate`](https://github.com/souen/signs/blob/main/check_burnout_signs.py#L31-L33) afin de ne pas refaire le calcul des taux (ils sont demandés deux fois), mais je me suis dit que c'était peut-être overkill ?

## 8. Affichage amical

Afin d'avoir un affichage plus lisible en sortie de script, j'utilise la librairie `tabulate`.
On aurait probablement pu s'en sortir avec des tabs et des `ljust()` et en comptant le nombre de caractères des noms, mais encore une fois, j'opte pour le plus rapide, en reposant sur les apps existantes.

## 9. Période de calcul des taux

Afin de pouvoir repérer les signaux de potentiels burnout, il me semble pertinent de pouvoir interroger les données sur une période particulière (par exemple, le dernier mois). J'ajoute les options `since` et `until` pour cela. Elles prennent en entrée des dates au format `YYYY-MM-DD`.

Améliorations possibles : prendre en compte des formats simplifiées. Ex: `YYYY` qui se traduirait par `YYYY-01-01`

## 10. Branche analysée

Le script ne considère que la branche active. Si on imagine un scénario catastrophe dans lequel un-e développeur-rice travaille depuis des mois, de nuit, non-stop, dans une branche à part, le script ne le repère pas!

## 11. Options de CLI

Afin que le script soit plus souple d'utilisation (préciser la période d'analyse, faire varier le nombre de commits minimum) et plus générique (choisir le dépôt git), j'utilise la librairie `click` pour rendre les options accessibles en ligne de commande : `--since`, `--until`, `--min-commits` et `--repo-url`. Je ne suis pas sûr que ce soit dans la consigne, mais je n'ai pas résisté à cette tentation!

Une fois de plus, il est possible de faire avec `argparse` plutôt qu'avec une librairie tierce, mais je trouve que `click` améliore la lisibilité du code.

## 12. Réflexion sur l'intention du script

Il me semble que ce qui pourrait être un indicateur de burnout/surcharge serait une variation des heures de commits de la personne vis-à-vis de sa norme, c'est-à-dire repérer un changement de comportement dans sa pratique quotidienne.

Ainsi, on pourrait, comme pistes:
* comparer la moyenne des heures de commits du dernier mois avec la moyenne de la période qui précède ce mois (ça n'est donc valable que pour les développeurs-euses présents-es sur le projet depuis au moins plusieurs mois) ;
* afficher les heures de commits sous forme de graphe, et ainsi répérer à l'oeil nu les variations de patterns.

Comme exploration, j'ai mis dans la branche `wip/graphic-results` une utilisation de `plotext` pour afficher, par développeur-euse, les heures de commit sur une ligne de temps.

## 13. Temps

Mis bout à bout, la réflexion, l'écriture du script et la doc (READ.me et ce texte) m'ont pris environ une journée de travail.

## 14. Tests/gestion des erreurs/philosophie générale

J'ai pris la consigne comme l'écriture d'un script ad hoc, ayant un "petit" périmètre, sans enjeu critique de production. Je suis donc parti sur quelque chose de simple, en privilégiant l'utilisation de librairies tierces, sans couverture de tests ni gestion d'erreur forte.