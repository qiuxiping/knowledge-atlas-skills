# Knowledge Atlas Skills

[English](README.md) · [简体中文](README.zh-CN.md) · **Français** · [Português](README.pt.md) · [Español](README.es.md)

Deux skills d'agent qui vous aident à apprendre à peu près n'importe quoi :

| Skill | Dossier | Rôle |
|---|---|---|
| **Knowledge Atlas** (carte de connaissances) | `skills/knowledge-atlas` | Transforme des fragments épars (« je ne connais qu'Amazon et Shopify… ») en une carte en quatre couches : vue d'ensemble → liste des concepts → liens entre eux → par où commencer. Produit un graphe HTML interactif et un résumé Markdown modifiable. |
| **Concept Orbit 3D** (visualisation de connaissances) | `skills/concept-orbit-3d` | Transforme une idée abstraite, spatiale ou mécanique (bicouche lipidique, mitochondrie, engrenages, topologie réseau…) en une démonstration 3D interactive de 3 à 5 scènes, dans un seul fichier HTML utilisable hors ligne. |

Les deux skills suivent le format [Agent Skills](https://agentskills.io) (`SKILL.md` + `references/` + `assets/` + `scripts/`) et ont été conçus et testés pour **WorkBuddy** ; la même arborescence fonctionne aussi avec Claude Code, Codex et les autres agents compatibles `SKILL.md`.

## Voir le résultat avant d'installer

Ouvrez les exemples fournis directement dans un navigateur — sans build ni réseau :

- `examples/cross-border-ecommerce/map/index.html` — Knowledge Atlas sur le e-commerce transfrontalier (18 concepts, 5 branches, 32 relations, 4 étapes d'apprentissage)
- `examples/cell-membrane/index.html` — Concept Orbit 3D sur la membrane cellulaire et les transports (4 scènes ; glisser pour pivoter, molette pour zoomer, `←`/`→` pour changer de scène)

Les sources modifiables se trouvent à côté (`map.json`, `scene.js`) : chaque HTML est généré à partir de ces fichiers par le script de build du skill.

## Installation

```bash
git clone https://github.com/<you>/knowledge-atlas-skills.git
cd knowledge-atlas-skills
./install.sh                       # installe les deux skills dans ~/.workbuddy/skills
# ./install.sh ~/.claude/skills    # ou tout autre dossier Agent Skills
```

Installation manuelle : copiez `skills/knowledge-atlas` et `skills/concept-orbit-3d` dans le dossier de skills de votre agent (pour WorkBuddy : `~/.workbuddy/skills/`), puis relancez l'application ou ouvrez une nouvelle conversation pour que les skills soient indexés.

**Prérequis**

- Python 3.9+ (bibliothèque standard uniquement, aucun `pip install`)
- Node.js est optionnel : il sert seulement à vérifier la syntaxe de `scene.js` avant le build
- Réseau nécessaire au **premier** build 3D uniquement : `three.js` r128 et `OrbitControls` (~630 Ko) sont téléchargés une fois puis mis en cache dans `assets/` du skill ; tout fonctionne ensuite hors ligne. Le dépôt ne les versionne volontairement pas. Les téléchargements sont épinglés à three.js r128 et vérifiés par une somme SHA-256 intégrée.

## Démarrage rapide

Décrivez simplement ce que vous voulez apprendre, dans n'importe quelle langue. Exemples :

**Knowledge Atlas**

- `知识地图：我想了解跨境电商，只知道亚马逊和独立站。`
- `Make me a knowledge map of rental housing for a fresh graduate in China.`
- `Dresse-moi une carte de connaissances du e-commerce transfrontalier ; je ne connais qu'Amazon et Shopify.`
- `Je veux comprendre le développement full-stack : par où commencer, et qu'est-ce que je peux sauter ?`

**Concept Orbit 3D**

- `知识可视化：把磷脂双分子层做成 3D 演示，分几幕讲清楚。`
- `Explique-moi la bicouche lipidique en 3D, en plusieurs scènes.`
- `Visualize how a four-stroke engine works as an interactive 3D scene.`
- `Transforme la poignée de main TCP en une explication 3D que je peux faire pivoter.`

Les deux skills se complètent : la carte d'abord pour situer le sujet, puis la 3D pour zoomen sur le concept qui n'a de sens qu'en volume. Chaque `SKILL.md` indique quand passer à l'autre skill.

## Comment fonctionne Knowledge Atlas

L'agent n'écrit qu'un fichier de données (`map.json`) puis lance `scripts/build_map.py` : le script valide le JSON et produit `index.html` + `map.md`. Quatre couches, toujours complètes :

| Couche | Question à laquelle elle répond | Ce que l'apprenant obtient |
|---|---|---|
| 1 · Vue d'ensemble | Que contient ce domaine ? Où suis-je ? | Périmètre, branches principales, et la position de chaque fragment apporté par l'utilisateur |
| 2 · Liste des concepts | Qu'est-ce que chaque partie, concrètement ? | Définition en langage clair, décision qu'elle éclaire, erreur fréquente, question d'auto-test, priorité (`must` / `optional` / `later`) |
| 3 · Mécanismes | Pourquoi ces éléments sont-ils liés ? | Relations typées (dépend de, cause, contient, contraint, arbitrage, contraste, flux, parallèle) et chaînes causales |
| 4 · Parcours d'action | Que faire d'abord ? Que laisser de côté ? | Quatre étapes (objectif, à apprendre, à faire, critère de réussite, durée), une liste « à sauter », jusqu'à 3 questions ouvertes |

La page interactive propose un graphe force-directed (clic, zoom, glisser, filtres par branche et priorité), des fiches par concept, la localisation des fragments, les chaînes causales et le parcours par étapes.

## Comment fonctionne Concept Orbit 3D

L'agent n'écrit qu'un fichier de scène (`scene.js`, exposant `window.VISUAL`) puis lance `scripts/build_visual.py` : le script vérifie la syntaxe, intègre `three.js` + `OrbitControls` + la scène, et produit un `index.html` autonome et hors ligne.

- 3 à 5 scènes par démonstration : ensemble → gros plan → mécanisme → retour à l'ensemble
- Chaque scène : conclusion en une phrase, mention « schéma non à l'échelle », 3 à 5 étiquettes pointées, trois points clés
- Interaction : glisser pour pivoter, molette ou ± pour zoomer, afficher/masquer les étiquettes, onglets ou `←`/`→`, cadrage automatique par scène
- Adapté au mobile : les étiquettes se raccourcissent, se masquent ou se déplacent sur écran étroit
- Explicitement schématique : « illustration géométrique, non à l'échelle » — ne remplace pas un schéma scientifique ou technique chiffré

`references/scene-authoring.md` documente toute l'API géométrique (sphère, boîte, cylindre, tube, hélice, révolution, tige, étiquette, animation, caméra, palette) ; `references/recipes.md` fournit des structures réutilisables (bicouche lipidique, organite, engrenages, ADN, réseau, surfaces).

## Arborescence du dépôt

```
knowledge-atlas-skills/
├── skills/
│   ├── knowledge-atlas/       # SKILL.md, references/{layers,schema}.md, assets/template.html, scripts/build_map.py
│   └── concept-orbit-3d/      # SKILL.md, references/{scene-authoring,recipes}.md, assets/template.html, scripts/build_visual.py
├── examples/
│   ├── cross-border-ecommerce/map/   # map.json + map.md + index.html généré
│   └── cell-membrane/                # scene.js + index.html généré
├── install.sh
└── README*.md                 # en · zh-CN · fr · pt · es
```

Les résultats sont écrits dans le dossier de travail courant sous `knowledge/<slug>/map/` et `knowledge/<slug>/visual/`. Pour modifier le contenu, éditez `map.json` ou `scene.js` puis relancez le build — ne modifiez jamais le HTML généré à la main.

## Choix de conception et limites

- **Aucun chiffre inventé.** Dès qu'un fait compte (prix, réglementation, données), le skill demande à l'agent de le vérifier ou de le marquer « à vérifier ».
- **Les mots de l'utilisateur sont conservés.** Les fragments sont repris tels quels et annotés (`mentionné` / `compris` / `incertain` / `mal compris`) plutôt que réécrits.
- **2D plutôt que 3D en cas de doute.** Flux, listes, comparaisons et parcours restent dans l'atlas 2D ; la 3D n'est utilisée que si la structure spatiale est ce qu'il faut expliquer.
- **Testé.** Les deux skills ont été vérifiés avec Playwright en bureau (1440 px) et mobile (390 px) : aucune erreur console, aucune requête externe à l'exécution.

## Crédits

La méthode s'appuie sur la lecture et la comparaison de plusieurs projets open source d'apprentissage et de visualisation : Graphify, Understand-Anything, codebase-to-course et visual-teach. `three.js` r128 et `OrbitControls` (MIT) sont récupérés au build et restent sous leurs licences respectives.

## Sécurité

Merci de signaler les vulnérabilités en privé — voir [SECURITY.md](SECURITY.md).

## Licence

MIT — voir [LICENSE](LICENSE).
