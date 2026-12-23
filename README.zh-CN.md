# Knowledge Atlas Skills

[English](README.md) · **简体中文** · [Français](README.fr.md) · [Português](README.pt.md) · [Español](README.es.md)

两个几乎能帮你学会任何东西的学习型 Agent Skill：

| 技能 | 目录 | 作用 |
|---|---|---|
| **知识地图 · Knowledge Atlas** | `skills/knowledge-atlas` | 把零碎的概念（"我只知道亚马逊和独立站"）补成一张四层领域地图：全局地图 → 知识清单 → 关联机制 → 行动路径。产出可交互 HTML 关系图 + 一份可编辑 Markdown。 |
| **知识可视化 · Concept Orbit 3D** | `skills/concept-orbit-3d` | 把抽象、依赖空间结构或运行机制的概念（磷脂双分子层、线粒体、齿轮、网络拓扑……）做成 3–5 幕交互式 3D 演示，单文件 HTML 离线可用。 |

两个技能都遵循 [Agent Skills](https://agentskills.io) 规范（`SKILL.md` + `references/` + `assets/` + `scripts/`），为 **WorkBuddy** 开发并实测；同一套目录同样适用于 Claude Code、Codex 等支持 `SKILL.md` 的 Agent。

## 先看效果再安装

直接用浏览器打开仓库里的示例，不需要构建、不需要联网：

- `examples/cross-border-ecommerce/map/index.html` — 知识地图 · 跨境电商（18 个概念、5 个分支、32 条关系、4 个学习阶段）
- `examples/cell-membrane/index.html` — 知识可视化 · 细胞膜与跨膜运输（4 幕；拖拽旋转、滚轮缩放、`←`/`→` 切幕）

示例的可编辑源文件就在旁边（`map.json`、`scene.js`），HTML 都是由技能自带的构建脚本从这些源文件生成的。

## 安装

```bash
git clone https://github.com/<you>/knowledge-atlas-skills.git
cd knowledge-atlas-skills
./install.sh                        # 安装到 ~/.workbuddy/skills
# ./install.sh ~/.claude/skills     # 或其它 Agent Skills 目录
```

手动安装：把 `skills/knowledge-atlas` 和 `skills/concept-orbit-3d` 复制到你的 Agent 技能目录（WorkBuddy 为 `~/.workbuddy/skills/`），重启或新开一个对话即可被检索到。

**环境要求**

- Python 3.9+（只用标准库，无需 `pip install`）
- Node.js 可选：只在构建 3D 前检查 `scene.js` 语法
- 仅**首次**构建 3D 时需要联网：`three.js` r128 与 `OrbitControls`（约 630 KB）会下载一次并缓存到技能的 `assets/` 目录，之后完全离线可用。仓库故意不提交这两个文件。下载按内置 SHA-256 校验。

## 快速上手

用任何语言直接说出你想学什么即可，典型说法：

**知识地图**

- `知识地图：我想了解跨境电商，只知道亚马逊和独立站。`
- `帮我理清大模型的知识体系，我只知道提示词和 Token。`
- `Make me a knowledge map of rental housing for a fresh graduate in China.`
- `我想理解全栈开发包含哪些东西，先学什么、什么可以以后再说？`

**知识可视化**

- `知识可视化：把磷脂双分子层做成 3D 演示，分几幕讲清楚。`
- `帮我把线粒体的结构做成能旋转的 3D 模型，标出关键部位。`
- `Visualize how a four-stroke engine works as an interactive 3D scene.`
- `把 TCP 三次握手做成能旋转的 3D 讲解。`

两个技能可串联：先用地图书定范围、看位置，再用 3D 钻进"必须看清空间结构"的那个概念。各自的 `SKILL.md` 里都写了什么时候交给对方。

## 知识地图怎么工作

Agent 只写一个数据文件（`map.json`），再运行 `scripts/build_map.py`：脚本校验 JSON 后渲染出 `index.html` + `map.md`。四层结构固定完整：

| 层级 | 回答的问题 | 用户能得到什么 |
|---|---|---|
| 一 · 全局地图 | 这个领域有什么？我在哪？ | 范围、主干分支，以及用户带来的每条碎片在地图上的位置 |
| 二 · 知识清单 | 每个部分具体是什么？ | 一句话人话定义、影响什么判断、常见误解、自测问题、优先级（`必学` / `选学` / `后置`） |
| 三 · 关联机制 | 这些东西为什么连在一起？ | 有类型的关系（依赖/因果/包含/约束/权衡/对比/流程/并列）与因果链 |
| 四 · 行动路径 | 我先做什么？什么能缓一缓？ | 四个阶段（目标、学什么、做什么、怎么算过关、时间），一份"先别学"清单，最多 3 个待解问题 |

页面提供：力导向关系图（点选、缩放、拖动、按分支与优先级筛选）、概念详情卡、碎片定位、因果链和分阶段路径。

## 知识可视化怎么工作

Agent 只写一个场景文件（`scene.js`，导出 `window.VISUAL`），再运行 `scripts/build_visual.py`：脚本做预检和语法检查，把 `three.js` + `OrbitControls` + 场景内联成单个离线 `index.html`。

- 每套 3–5 幕：整体 → 局部 → 机制 → 回到整体
- 每幕一句话结论、示意性图注、3–5 个指向标签、三条要点
- 交互：拖拽旋转、滚轮或 ± 缩放、标签开关、点击上方分幕或按 `←`/`→`、每幕自动取景
- 窄屏适配：手机上标签自动换短词、隐藏次要项或改位，每屏不超过 4 个
- 明确标注"三维几何示意 · 非按比例"，不替代有实测数据的科研图或工程图

`references/scene-authoring.md` 是完整几何 API 文档（球、盒、柱、管、螺旋、旋转体、连杆、标签、动画、相机、配色）；`references/recipes.md` 提供可复用结构配方（磷脂双层、细胞器、齿轮、DNA、网络、曲面）。

## 仓库结构

```
knowledge-atlas-skills/
├── skills/
│   ├── knowledge-atlas/       # SKILL.md、references/{layers,schema}.md、assets/template.html、scripts/build_map.py
│   └── concept-orbit-3d/      # SKILL.md、references/{scene-authoring,recipes}.md、assets/template.html、scripts/build_visual.py
├── examples/
│   ├── cross-border-ecommerce/map/   # map.json + map.md + 生成的 index.html
│   └── cell-membrane/                # scene.js + 生成的 index.html
├── install.sh
└── README*.md                 # 英 · 中 · 法 · 葡 · 西
```

产物写到当前工作区的 `knowledge/<slug>/map/` 和 `knowledge/<slug>/visual/`。要改内容就改 `map.json` 或 `scene.js` 后重跑构建脚本，不要手改生成的 HTML。

## 设计说明与边界

- **不编造数字。** 涉及价格、法规、具体数值时，技能要求 Agent 先核实，或标注"待核实"。
- **保留用户原话。** 用户带来的碎片原词不动，只在旁边标注状态（`提到` / `理解` / `存疑` / `误解`）。
- **能 2D 就不 3D。** 流程、清单、对比、学习路径留在二维地图；只有空间结构本身讲不清时才上 3D。
- **已实测。** 两个技能都用 Playwright 在桌面（1440 px）和手机（390 px）视口跑过：运行时零控制台报错、零外部请求。

## 致谢

方法上参考并对比了若干开源的学习/知识可视化项目：Graphify、Understand-Anything、codebase-to-course、visual-teach。构建时拉取的 `three.js` r128 与 `OrbitControls` 采用 MIT 许可，遵循其各自许可证。

## 安全

漏洞请私下报告，方式见 [SECURITY.md](SECURITY.md)。

## 许可证

MIT，见 [LICENSE](LICENSE)。
