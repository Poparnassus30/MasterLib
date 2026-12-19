# Module Benchmark — D17 (préparation autonome)

2026-12-19 — P0007 introduit le premier instrument de mesure, dans `src/mastermodule/module/module_benchmark/`. C'est un outil destiné à devenir un module ; aucune dépendance au runtime pour la collecte Linux, aucun manifeste ni admission par ModuleController avant D09a. Une seule implémentation ; aucun package MasterTools créé. D09a définira l’admission manuelle et l’aide découverte ; D09b les déclenchements automatiques autorisés. ServiceIhm reste la source des métriques internes.

## Contrat et utilisation

Dépendances : Python >=3.10, psutil ; le profil facultatif MasterLib utilise le validateur existant de coordonnées web. À partir du clone, sans installer MasterLib :

```bash
cd ~/github/MasterLib/src/mastermodule/module/module_benchmark
python3 main.py --pid 1234 --phase repos --duration 30 --interval 1   --output /tmp/benchmark-repos.json
```

Remplacer 1234 par le PID d'un processus de test ; `--pid` répétable pour plusieurs racines (par exemple Rich externe). L'outil ne démarre ni n'arrête, ne signale ni ne modifie les cibles. Il suit les PID et leurs heures de création, observe les descendants déjà vus, exclut son propre PID et échantillonne les CPU, RSS, threads, ressources hôte et coût du collecteur. Le premier delta CPU est inconnu ; 100 % correspond à un cœur ; RSS additionnée peut compter plusieurs fois la mémoire partagée. Les descendants très courts peuvent échapper à l'échantillonnage, les accès refusés et relevés manquants sont signalés. Les agrégats complets excluent les relevés incomplets ; p50/p95 sont au rang supérieur, aucune signification statistique garantie avec peu de mesures.

`--repo /racine/git` répétable : SHA et état local ; ne pas comparer sans bases, charge et environnement identifiés. Durée bornée à 600 s, intervalle 0,25–60 s, au maximum 2400 relevés ; indiquer un fichier JSON nouveau dans un dossier existant, non écrasé, droits privés. Aucun rapport n'est suivi automatiquement ; relire avant partage.

## Profil MasterLib (optionnel)

Avec une instance **temporaire dédiée**, relever le PID du Kernel (`master status`), et localiser son fichier `*.bus.endpoint.json.web.json` dans son répertoire runtime privé. Ajouter :

```bash
python3 main.py --pid 1234 --phase snapshot_http --duration 30 --interval 1   --web-endpoint /chemin/prive/projet.bus.endpoint.json.web.json   --repo ~/github/MasterLib --repo ~/github/reinerouge   --output /tmp/benchmark-snapshot.json
```

Le profil lit l'endpoint avec le validateur existant, vérifie que le PID web appartient aux processus observés, puis effectue uniquement GET /api/snapshot sur loopback authentifié (sans redirection ni proxy). Il conserve statut HTTP, durée, taille de réponse, fraîcheur, séquence de métriques, révision, nombre d'entrées registre et agrégats numériques des métriques internes. Ni jeton, ni réponse brute, ni chemins ou identifiants du registre ne sont conservés. Une lecture HTTP constitue elle-même une charge ; elle n'est pas un rendu graphique et ne doit pas être activée dans la phase de repos pur. Les sauts de séquence ne sont pas assimilables à des pertes de bus.

## Phases suivantes (D17)

P0007 vérifie l'instrument, pas les performances cibles. Sur environnement isolé et comparable : repos, Rich, web trace OFF/ON réelle, plusieurs clients HTTP, Pyreverse full/jobs successifs, charge/rétention contrôlée, retour au repos. Ajouter les mesures de trace (curseur, volumes/pertes), états des jobs, automatisation des phases et comparaison des rapports ; ne pas fixer de seuil ni modifier le runtime avant données. Voir [carnet](../../../suivi/CARNET_ROUTE.md#4-d17--cadrage-proposé-avant-tout-patch-de-performance) et [analyse](../../../analyse_code/ANALYSE_CODE.md).

2026-12-19 — Test autonome ThinkPad transmis par Nicolas : `sleep 10`, durée demandée 5 s, intervalle 1 s, 5 relevés complets, 0 erreur/intervalle manqué, CPU cible 0 %, RSS 2 498 560 octets, 1 thread ; observateur RSS 16 424 960 octets, CPU médian 1 % d'un cœur. Python 3.12.3, psutil 6.1.0, 12 CPU logiques. La collecte démarre à t=0 et finit après le cinquième relevé (t≈4,008 s) : clarifier durée de campagne vs étendue échantillonnée avant comparaisons D17. Le rapport n'inclut pas les SHA (`--repo` omis) ; ce n'est pas une référence de performance du runtime.

## Historique P0007 — texte remplacé par P0008

> ["
> 2026-12-19 — P0007 introduit le premier instrument de mesure, dans `src/mastermodule/module/module_benchmark/`. C'est un outil destiné à devenir un module ; aucune dépendance au runtime pour la collecte Linux, aucun manifeste ni admission par ModuleController avant D09. Une seule implémentation ; aucun package MasterTools créé. Le mode intégré et le contrat execute/payload seront définis en D09. ServiceIhm reste la source des métriques internes.
> "]

2026-12-19 — P0009 prépare le socle générique et teste un module supplémentaire isolé, sans modifier Benchmark ni son rapport. Son manifeste et adaptateur intégré sont le prochain lot D09a après validation terrain ; `master benchmark` n’est pas encore disponible. La CLI autonome reste celle de P0007.
