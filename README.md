# Knowledge Atlas Skills

**English** · [简体中文](README.zh-CN.md) · [Français](README.fr.md) · [Português](README.pt.md) · [Español](README.es.md)

Two agent skills that help you learn almost anything:

| Skill | Folder | What it does |
|---|---|---|
| **Knowledge Atlas**（知识地图） | `skills/knowledge-atlas` | Turns scattered fragments ("I only know Amazon and Shopify…") into a four-layer map of a field: global map → concept list → how things connect → what to learn first. Outputs an interactive HTML graph plus an editable Markdown summary. |
| **Concept Orbit 3D**（知识可视化） | `skills/concept-orbit-3d` | Turns hard, spatial or mechanical ideas (lipid bilayer, mitochondria, gears, network topology…) into a 3–5 scene interactive 3D explainer that runs offline in a single HTML file. |

Each skill follows the [Agent Skills](https://agentskills.io) pattern (`SKILL.md` + `references/` + `assets/` + `scripts/`) and was built and tested for **WorkBuddy**; the same folder layout also works with Claude Code, Codex and other `SKILL.md`-compatible agents.

## See it before installing

Open the bundled examples directly in a browser — no build, no network:

- `examples/cross-border-ecommerce/map/index.html` — Knowledge Atlas on cross-border e-commerce (18 concepts, 5 branches, 32 relations, 4 learning stages)
- `examples/cell-membrane/index.html` — Concept Orbit 3D on the cell membrane and transport (4 scenes; drag to rotate, scroll to zoom, `←`/`→` to switch scenes)

The editable sources sit next to them (`map.json`, `scene.js`), and every HTML was generated from those sources by the skill's own build script.

## Install

```bash
git clone https://github.com/<you>/knowledge-atlas-skills.git
cd knowledge-atlas-skills
./install.sh                 # installs both skills into ~/.workbuddy/skills
# ./install.sh ~/.claude/skills     # or any other Agent Skills directory
```

Manual install: copy `skills/knowledge-atlas` and `skills/concept-orbit-3d` into your agent's skills directory (for WorkBuddy: `~/.workbuddy/skills/`). Restart or start a new conversation so the skills get indexed.

**Requirements**

- Python 3.9+ (standard library only — no `pip install` needed)
- Node.js is optional: used only to syntax-check `scene.js` before building
- Network access on the **first** 3D build only. `three.js` r128 and `OrbitControls` (~630 KB total) are downloaded once and cached under the skill's `assets/` folder; afterwards everything works offline. The repo intentionally does not commit them. Downloads are pinned to three.js r128 and verified against a built-in SHA-256 checksum.

## Quick start

Just describe what you want to learn, in any language. Typical prompts:

**Knowledge Atlas**

- `知识地图：我想了解跨境电商，只知道亚马逊和独立站。`
- `帮我理清大模型的知识体系，我只知道提示词和 Token。`
- `Make me a knowledge map of rental housing for a fresh graduate in China.`
- `I want to understand full-stack development — where do I start, and what can I skip?`

**Concept Orbit 3D**

- `知识可视化：把磷脂双分子层做成 3D 演示，分几幕讲清楚。`
- `帮我把线粒体的结构做成能旋转的 3D 模型，标出关键部位。`
- `Visualize how a four-stroke engine works as an interactive 3D scene.`
- `Turn the TCP handshake into a 3D explainer I can rotate.`

The two skills are designed to compose: map first to see where a topic sits, then 3D to zoom into the concept that only makes sense spatially. Each skill's `SKILL.md` tells the agent when to hand off to the other.

## How Knowledge Atlas works

The agent writes one data file (`map.json`) and runs `scripts/build_map.py`; the script validates it and renders `index.html` + `map.md`. Four layers, always complete:

| Layer | Question it answers | What the learner gets |
|---|---|---|
| 1 · Global map | What is in this field? Where am I? | Scope, main branches, and a position marker for every fragment the user brought |
| 2 · Concept list | What exactly is each part? | Plain-language definition, why it matters, common misconception, a self-test question, priority (`must` / `optional` / `later`) |
| 3 · Mechanisms | Why are these connected? | Typed relations (depends on, causes, contains, constrains, trades off, contrasts, flows to, parallels) plus causal chains |
| 4 · Action path | What do I do first? What can I skip? | Four stages with goal, learn, do, check, time; a skip list; up to 3 open questions |

The interactive page offers a force-directed graph (click, zoom, drag, filter by branch/priority), per-concept detail cards, fragment location, causal chains and the staged path.

## How Concept Orbit 3D works

The agent writes one scene file (`scene.js` exporting `window.VISUAL`) and runs `scripts/build_visual.py`; the script syntax-checks it, inlines `three.js` + `OrbitControls` + the scene, and writes a single offline `index.html`.

- 3–5 scenes per deck: overview → close-up → mechanism → back to the whole
- Each scene has a one-line conclusion, a schematic caption, 3–5 pointed labels and three key takeaways
- Interaction: drag to rotate, scroll or ± to zoom, toggle labels, click tabs or press `←`/`→`, automatic framing per scene
- Mobile-aware: labels shrink, hide or reposition on narrow screens
- Explicitly schematic: "geometric illustration, not to scale" — not a substitute for molecular or engineering drawings with measured data

`references/scene-authoring.md` documents the full geometry API (sphere, box, cylinder, tube, helix, lathe, rod, label, animation, camera, palette); `references/recipes.md` holds reusable structures (lipid bilayer, organelle, gears, DNA, network, surfaces).

## Repository layout

```
knowledge-atlas-skills/
├── skills/
│   ├── knowledge-atlas/       # SKILL.md, references/{layers,schema}.md, assets/template.html, scripts/build_map.py
│   └── concept-orbit-3d/      # SKILL.md, references/{scene-authoring,recipes}.md, assets/template.html, scripts/build_visual.py
├── examples/
│   ├── cross-border-ecommerce/map/   # map.json + map.md + built index.html
│   └── cell-membrane/                # scene.js + built index.html
├── install.sh
└── README*.md                 # en · zh-CN · fr · pt · es
```

Outputs are written into the current workspace under `knowledge/<slug>/map/` and `knowledge/<slug>/visual/`. To change content, edit `map.json` or `scene.js` and re-run the build script — never hand-edit the generated HTML.

## Design notes & limits

- **No made-up numbers.** When a fact matters (prices, regulations, figures), the skill instructions require the agent to verify it or mark it "to be verified".
- **User's words are kept.** Fragments the user brought are preserved verbatim in the map and annotated with a status (`mentioned` / `understood` / `unsure` / `misunderstood`) rather than silently rewritten.
- **2D over 3D when in doubt.** Flows, lists, comparisons and learning paths stay in the 2D atlas; 3D is used only when spatial structure is what needs explaining.
- **Tested.** Both skills were exercised with Playwright on desktop (1440 px) and mobile (390 px) viewports: zero console errors, zero external requests at runtime.

## Credits

The approach grew out of reading and comparing several open-source learning and knowledge-visualisation projects: Graphify, Understand-Anything, codebase-to-course and visual-teach. `three.js` r128 and its `OrbitControls` (MIT) are fetched at build time and remain under their own licenses.

## Security

Please report vulnerabilities privately — see [SECURITY.md](SECURITY.md).

## License

MIT — see [LICENSE](LICENSE).
