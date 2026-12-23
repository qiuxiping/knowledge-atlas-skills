# map.json 字段规范

把内容写成一个 JSON 文件：`knowledge/<slug>/map/map.json`，然后运行构建脚本。所有文本用字符串；不要写 HTML 标签或 Markdown 语法（模板会负责排版）。

## 顶层结构

```json
{
  "title": "跨境电商",
  "subtitle": "从两个平台名字，到一张能落地的出海地图",
  "scope": {
    "statement": "跨境电商不是“选个平台开店”，而是把供给、流量、履约、资金四条线接起来的系统。",
    "view": "从 0 起步的个人卖家视角",
    "goal": "判断先做亚马逊还是独立站，并说清各自的前置条件",
    "boundary": "只覆盖 B2C 零售出海；不含 B2B 大宗贸易与各国税制细则。"
  },
  "overview": [
    "第一段：这个领域真正的主线与瓶颈是什么。",
    "第二段：主干分支如何拼接成一条链。",
    "第三段（可选）：新手最容易走偏的方向。"
  ],
  "branches": [
    { "id": "supply", "name": "选品与供应链", "summary": "决定卖什么、成本多少、能不能持续供货。" }
  ],
  "fragments": [
    { "text": "亚马逊", "status": "提到", "note": "第三方平台，卖家常说的“平台站”的主体。", "node": "amazon" }
  ],
  "nodes": [
    {
      "id": "amazon",
      "name": "亚马逊",
      "en": "Amazon",
      "branch": "supply",
      "tier": "必学",
      "def": "……",
      "why": "……",
      "myth": "……",
      "check": "……"
    }
  ],
  "relations": [
    { "from": "selection", "to": "amazon", "type": "依赖", "text": "选错品，平台流量和广告只会加速亏损。" }
  ],
  "mechanisms": [
    { "title": "……", "type": "正反馈", "body": "……", "chain": ["amazon", "ranking", "traffic"] }
  ],
  "path": [
    {
      "stage": "0",
      "title": "先把两个平台放回同一条链",
      "time": "今天 · 30 分钟",
      "goal": "能手写出“货 → 流量 → 成交 → 履约 → 回款”五步，并标出亚马逊和独立站各在哪几步。",
      "learn": ["亚马逊与独立站各自的位置（学到能口述区别即可）"],
      "do": "……",
      "check": ["……", "……"]
    }
  ],
  "skip": [
    { "item": "ERP、VAT 等工具与合规名词", "reason": "……" }
  ],
  "questions": ["……"]
}
```

## 字段约束

| 字段 | 必填 | 约束 |
|---|---|---|
| `title` | 是 | 领域名，≤ 20 字 |
| `subtitle` | 否 | 一句话副标题，≤ 40 字 |
| `scope.statement` / `view` / `goal` / `boundary` | 是 | 各一句话；`boundary` 可包含"如果……则路线不同" |
| `overview` | 是 | 2–3 段，每段 40–160 字 |
| `branches[].id` | 是 | 小写字母/数字/短横线，唯一 |
| `branches[].name` / `summary` | 是 | 名称 ≤ 14 字；summary ≤ 50 字 |
| `branches[].color` | 否 | 可省略（模板自动配色）；也可填 `#RRGGBB` |
| `fragments[].text` | 是 | 用户原话/原词，不改写 |
| `fragments[].status` | 是 | `提到` / `理解` / `存疑` / `误解` |
| `fragments[].note` | 是 | 确认、澄清或修正；≤ 80 字 |
| `fragments[].node` | 是 | 对应节点 id，或 `null` |
| `nodes[].id` | 是 | 小写字母/数字/短横线，唯一 |
| `nodes[].name` | 是 | 概念名，≤ 16 字 |
| `nodes[].en` | 否 | 英文/原文名，可省略或 `""` |
| `nodes[].branch` | 是 | 必须是某个 `branches[].id` |
| `nodes[].tier` | 是 | `必学` / `选学` / `后置` |
| `nodes[].def` / `why` / `myth` / `check` | 是 | 见 `layers.md`；`check` 用问句 |
| `relations[].from` / `to` | 是 | 必须是节点 id，且 `from ≠ to` |
| `relations[].type` | 是 | `依赖` / `因果` / `包含` / `约束` / `权衡` / `对比` / `流程` / `并列` |
| `relations[].text` | 是 | 含因果或决定关系，≤ 70 字 |
| `mechanisms[].title` / `body` | 是 | title ≤ 24 字；body 80–180 字 |
| `mechanisms[].type` | 是 | `因果链` / `正反馈` / `负反馈` / `约束` / `权衡` / `阶段模型` |
| `mechanisms[].chain` | 是 | 节点 id 数组，2–6 个，按顺序 |
| `path[].stage` | 是 | 用 `"0"` `"1"` `"2"` `"3"`，四阶段齐全 |
| `path[].title` / `time` / `goal` / `do` | 是 | 各一句话；`do` 要具体、可执行 |
| `path[].learn` | 是 | 字符串数组，2–5 条 |
| `path[].check` | 是 | 字符串数组，2–3 条问句，考应用 |
| `skip[].item` / `reason` | 是 | 3–5 组 |
| `questions` | 否 | 字符串数组，≤ 3 条，可为 `[]` |

## 构建脚本行为

```bash
python3 ~/.workbuddy/skills/knowledge-atlas/scripts/build_map.py \
  --data knowledge/<slug>/map/map.json --out knowledge/<slug>/map/
```

- 校验失败：打印 `[ERROR] ...` 并以非零退出，不写文件；按提示改 `map.json` 后重跑。
- 校验通过：写 `index.html`（单文件，数据与样式脚本全部内联）和 `map.md`（由同一份数据生成）。
- 警告 `[WARN]` 不阻断，但应当逐条处理（如孤立节点、必学节点过多）。
- 中文引号、换行、`<` `>` 等字符由脚本安全转义，正常书写即可。

## 关系图阅读方式（写给用户的一句话）

- 节点颜色 = 分支；节点大小 = 重要度（必学 > 选学 > 后置）；带虚线琥珀圈的是你原话里提到的概念。
- 连线颜色 = 关系类型（依赖灰蓝、因果砖红、包含赭石、约束深棕、权衡金、对比紫、流程墨绿、并列浅灰）。
- 点击节点看详情，滚轮缩放，拖背景平移，拖节点调整位置。
