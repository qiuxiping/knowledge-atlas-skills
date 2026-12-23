#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""knowledge-atlas builder: validate map.json -> write index.html + map.md.

Usage:
  python3 build_map.py --data path/to/map.json --out path/to/output_dir
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_DIR / "assets" / "template.html"
PLACEHOLDER = "/*__DATA__*/null"
TITLE_TOKEN = "__TITLE__"

TIERS = ["必学", "选学", "后置"]
STATUSES = ["提到", "理解", "存疑", "误解"]
REL_TYPES = ["依赖", "因果", "包含", "约束", "权衡", "对比", "流程", "并列"]
MECH_TYPES = ["因果链", "正反馈", "负反馈", "约束", "权衡", "阶段模型"]
STAGES = ["0", "1", "2", "3"]

errors = []
warnings = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def is_text(v):
    return isinstance(v, str) and v.strip() != ""


def req_str(obj, key, where, limit=None):
    v = obj.get(key)
    if not is_text(v):
        err(f"{where}.{key} 不能为空")
        return ""
    v = v.strip()
    if limit and len(v) > limit:
        warn(f"{where}.{key} 有 {len(v)} 字，建议控制在 {limit} 字以内")
    return v


def check_id(v):
    return isinstance(v, str) and re.fullmatch(r"[a-z0-9][a-z0-9\-]*", v) is not None


def validate(d):
    if not isinstance(d, dict):
        err("顶层必须是 JSON 对象")
        return

    req_str(d, "title", "顶层", 20)
    if "subtitle" in d and not isinstance(d["subtitle"], str):
        err("subtitle 必须是字符串")

    # ---- scope
    scope = d.get("scope")
    if not isinstance(scope, dict):
        err("缺少 scope 对象（statement / view / goal / boundary）")
    else:
        for k, lim in [("statement", 120), ("view", 40), ("goal", 60), ("boundary", 160)]:
            req_str(scope, k, "scope", lim)

    # ---- overview
    ov = d.get("overview")
    if not isinstance(ov, list) or not ov:
        err("overview 必须是非空数组（2–3 段）")
    else:
        if not 2 <= len(ov) <= 4:
            warn(f"overview 目前 {len(ov)} 段，建议 2–3 段")
        for i, p in enumerate(ov):
            if not is_text(p):
                err(f"overview[{i}] 不能为空")

    # ---- branches
    branches = d.get("branches")
    branch_ids = set()
    if not isinstance(branches, list) or not branches:
        err("branches 必须是非空数组（3–6 个分支）")
        branches = []
    else:
        if not 3 <= len(branches) <= 6:
            warn(f"branches 目前 {len(branches)} 个，建议 3–6 个")
        for i, b in enumerate(branches):
            w = f"branches[{i}]"
            if not isinstance(b, dict):
                err(f"{w} 必须是对象")
                continue
            bid = b.get("id")
            if not check_id(bid):
                err(f"{w}.id 必须是小写字母/数字/短横线")
            elif bid in branch_ids:
                err(f"{w}.id 重复：{bid}")
            else:
                branch_ids.add(bid)
            req_str(b, "name", w, 14)
            req_str(b, "summary", w, 50)
            if b.get("color") and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(b.get("color"))):
                err(f"{w}.color 必须是 #RRGGBB 或省略")

    # ---- nodes
    nodes = d.get("nodes")
    node_ids = set()
    tier_count = {"必学": 0, "选学": 0, "后置": 0}
    if not isinstance(nodes, list) or not nodes:
        err("nodes 必须是非空数组（12–30 个概念）")
        nodes = []
    else:
        if not 12 <= len(nodes) <= 30:
            warn(f"nodes 目前 {len(nodes)} 个，建议 12–30 个")
        for i, n in enumerate(nodes):
            w = f"nodes[{i}]"
            if not isinstance(n, dict):
                err(f"{w} 必须是对象")
                continue
            nid = n.get("id")
            if not check_id(nid):
                err(f"{w}.id 必须是小写字母/数字/短横线")
            elif nid in node_ids:
                err(f"{w}.id 重复：{nid}")
            else:
                node_ids.add(nid)
            req_str(n, "name", w, 16)
            if n.get("en") is not None and not isinstance(n.get("en"), str):
                err(f"{w}.en 必须是字符串")
            if n.get("branch") not in branch_ids:
                err(f"{w}.branch 指向不存在的分支：{n.get('branch')!r}")
            tier = n.get("tier")
            if tier not in TIERS:
                err(f"{w}.tier 必须是 必学/选学/后置，当前 {tier!r}")
            else:
                tier_count[tier] += 1
            req_str(n, "def", w, 80)
            req_str(n, "why", w, 70)
            req_str(n, "myth", w, 70)
            req_str(n, "check", w, 80)
            if is_text(n.get("check")) and not n["check"].strip().endswith(("？", "?")):
                warn(f"{w}.check 建议写成问句（以 ? 结尾）")

    if nodes and tier_count["必学"] == 0:
        err("至少要有一个 必学 节点")
    if tier_count["必学"] > 15:
        warn(f"必学节点有 {tier_count['必学']} 个，建议 8–15 个，否则学习者会失去焦点")

    # ---- fragments
    frags = d.get("fragments")
    frag_nodes = set()
    if not isinstance(frags, list):
        err("fragments 必须是数组（没有碎片时写 []）")
        frags = []
    else:
        for i, f in enumerate(frags):
            w = f"fragments[{i}]"
            if not isinstance(f, dict):
                err(f"{w} 必须是对象")
                continue
            req_str(f, "text", w, 30)
            st = f.get("status")
            if st not in STATUSES:
                err(f"{w}.status 必须是 提到/理解/存疑/误解，当前 {st!r}")
            req_str(f, "note", w, 90)
            nd = f.get("node", None)
            if nd is not None and nd not in node_ids:
                err(f"{w}.node 指向不存在的节点：{nd!r}（没有对应节点请写 null）")
            if nd in node_ids:
                frag_nodes.add(nd)

    # ---- relations
    rels = d.get("relations")
    if not isinstance(rels, list) or not rels:
        err("relations 必须是非空数组")
        rels = []
    deg = {nid: 0 for nid in node_ids}
    seen_pairs = set()
    for i, r in enumerate(rels):
        w = f"relations[{i}]"
        if not isinstance(r, dict):
            err(f"{w} 必须是对象")
            continue
        a, b = r.get("from"), r.get("to")
        if a not in node_ids:
            err(f"{w}.from 指向不存在的节点：{a!r}")
        if b not in node_ids:
            err(f"{w}.to 指向不存在的节点：{b!r}")
        if a == b:
            err(f"{w}.from 和 to 不能相同：{a!r}")
        if r.get("type") not in REL_TYPES:
            err(f"{w}.type 必须是 {'/'.join(REL_TYPES)}，当前 {r.get('type')!r}")
        t = req_str(r, "text", w, 80)
        if t and any(t.strip().startswith(x) for x in ("相关", "有联系", "有关联", "互相影响")):
            warn(f"{w}.text 太笼统（“{t[:12]}…”），请写清方向和原因")
        if a in deg:
            deg[a] += 1
        if b in deg:
            deg[b] += 1
        key = tuple(sorted([str(a), str(b)]))
        if key in seen_pairs:
            warn(f"{w} 与前面的关系连接了同一对节点（{a} ↔ {b}），确认是否必要")
        seen_pairs.add(key)

    if nodes and rels:
        orphans = [nid for nid, dv in deg.items() if dv == 0]
        if orphans:
            err(f"存在孤立节点（没有任何关系）：{', '.join(orphans)} —— 补关系或删节点")
        missing = [nid for nid in frag_nodes if deg.get(nid, 0) == 0]
        if missing:
            err(f"用户提到的概念没有连线：{', '.join(missing)}")
        if len(rels) < len(nodes):
            warn(f"关系数 {len(rels)} 少于节点数 {len(nodes)}，建议至少 1.5 倍，让“机制”站得住")

    # ---- mechanisms
    mechs = d.get("mechanisms")
    if not isinstance(mechs, list) or not mechs:
        err("mechanisms 必须是非空数组（3–4 个）")
        mechs = []
    else:
        if not 2 <= len(mechs) <= 5:
            warn(f"mechanisms 目前 {len(mechs)} 个，建议 3–4 个")
        for i, m in enumerate(mechs):
            w = f"mechanisms[{i}]"
            if not isinstance(m, dict):
                err(f"{w} 必须是对象")
                continue
            req_str(m, "title", w, 28)
            if m.get("type") not in MECH_TYPES:
                err(f"{w}.type 必须是 {'/'.join(MECH_TYPES)}，当前 {m.get('type')!r}")
            req_str(m, "body", w, 220)
            chain = m.get("chain")
            if not isinstance(chain, list) or not (2 <= len(chain) <= 6):
                err(f"{w}.chain 必须是 2–6 个节点 id 的数组")
            else:
                for cid in chain:
                    if cid not in node_ids:
                        err(f"{w}.chain 指向不存在的节点：{cid!r}")

    # ---- path
    path = d.get("path")
    if not isinstance(path, list):
        err("path 必须是数组（阶段 0–3）")
        path = []
    else:
        got = []
        for i, s in enumerate(path):
            w = f"path[{i}]"
            if not isinstance(s, dict):
                err(f"{w} 必须是对象")
                continue
            st = str(s.get("stage", ""))
            if st not in STAGES:
                err(f"{w}.stage 必须是 0/1/2/3，当前 {s.get('stage')!r}")
            else:
                got.append(st)
            req_str(s, "title", w, 30)
            req_str(s, "time", w, 20)
            req_str(s, "goal", w, 100)
            req_str(s, "do", w, 160)
            learn = s.get("learn")
            if not isinstance(learn, list) or not 1 <= len(learn) <= 6:
                err(f"{w}.learn 必须是 1–6 条字符串的数组")
            else:
                for j, x in enumerate(learn):
                    if not is_text(x):
                        err(f"{w}.learn[{j}] 不能为空")
            checks = s.get("check")
            if not isinstance(checks, list) or not 1 <= len(checks) <= 4:
                err(f"{w}.check 必须是 1–4 条问句的数组")
            else:
                for j, x in enumerate(checks):
                    if not is_text(x):
                        err(f"{w}.check[{j}] 不能为空")
        if set(got) != set(STAGES) or len(got) != len(set(got)):
            err(f"path 必须恰好覆盖阶段 0、1、2、3 各一次，当前：{got}")

    # ---- skip / questions
    skip = d.get("skip")
    if not isinstance(skip, list):
        err("skip 必须是数组（先别学清单，可写 []）")
    else:
        if skip and not 1 <= len(skip) <= 6:
            warn(f"skip 目前 {len(skip)} 条，建议 3–5 条")
        for i, s in enumerate(skip):
            w = f"skip[{i}]"
            if not isinstance(s, dict):
                err(f"{w} 必须是对象")
                continue
            req_str(s, "item", w, 40)
            req_str(s, "reason", w, 100)

    qs = d.get("questions", [])
    if not isinstance(qs, list):
        err("questions 必须是数组")
    elif len(qs) > 3:
        err("questions 最多 3 条")
    else:
        for i, q in enumerate(qs):
            if not is_text(q):
                err(f"questions[{i}] 不能为空")

    return {
        "branches": branches, "nodes": nodes, "rels": rels, "frags": frags,
        "mechs": mechs, "path": path, "skip": skip or [], "qs": qs if isinstance(qs, list) else [],
    }


# --------------------------------------------------------------------------- #
#  Markdown
# --------------------------------------------------------------------------- #
def md_cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ").strip()


def to_markdown(d, parts):
    L = []
    A = L.append
    A(f"# {d['title']} · 知识地图")
    A("")
    if d.get("subtitle"):
        A(f"> {d['subtitle']}")
        A("")
    scope = d.get("scope", {})
    A(f"> **本次范围**：{scope.get('statement', '')}")
    A(">")
    A(f"> - **视角**：{scope.get('view', '')}")
    A(f"> - **终点**：{scope.get('goal', '')}")
    A(f"> - **边界**：{scope.get('boundary', '')}")
    A("")
    A("---")
    A("")

    # 0 fragments
    A("## 0 · 你带来的线索，现在都有了位置")
    A("")
    if parts["frags"]:
        A("| 你说的词 | 判断 | 它其实指什么 / 怎么修正 | 对应概念 |")
        A("|---|---|---|---|")
        for f in parts["frags"]:
            nd = f.get("node")
            node_name = ""
            if nd:
                for n in parts["nodes"]:
                    if n.get("id") == nd:
                        node_name = n.get("name", nd)
                        break
            A(f"| {md_cell(f.get('text', ''))} | {md_cell(f.get('status', ''))} | {md_cell(f.get('note', ''))} | {md_cell(node_name or '—')} |")
    else:
        A("这次没有提供碎片线索，地图按领域的典型问题展开。")
    A("")

    # 1 global map
    A("## 1 · 全局地图")
    A("")
    for p in d.get("overview", []):
        A(str(p).strip())
        A("")
    A("### 主干分支")
    A("")
    A("| 编号 | 分支 | 在整条链上负责什么 | 概念数 |")
    A("|---|---|---|---|")
    for i, b in enumerate(parts["branches"]):
        cnt = sum(1 for n in parts["nodes"] if n.get("branch") == b.get("id"))
        A(f"| {i + 1:02d} | **{md_cell(b.get('name', ''))}** | {md_cell(b.get('summary', ''))} | {cnt} |")
    A("")
    A("> 交互式关系图见同目录 `index.html`：节点颜色 = 分支，圆越大越要先学，虚线琥珀圈 = 你提到的词；点击节点看详情，滚轮缩放、拖背景平移。")
    A("")

    # 2 knowledge list
    A("## 2 · 知识清单")
    A("")
    for bi, b in enumerate(parts["branches"]):
        lst = [n for n in parts["nodes"] if n.get("branch") == b.get("id")]
        if not lst:
            continue
        A(f"### 2.{bi + 1} {b.get('name', '')}")
        A("")
        A(f"*{b.get('summary', '')}*")
        A("")
        for n in lst:
            en = f" `{n.get('en')}`" if n.get("en") else ""
            A(f"#### {n.get('name', '')}{en} · {n.get('tier', '')}")
            A("")
            A(f"- **一句话是什么**：{n.get('def', '')}")
            A(f"- **为什么重要**：{n.get('why', '')}")
            A(f"- **容易误解**：{n.get('myth', '')}")
            A(f"- **自测**：{n.get('check', '')}")
            A("")
    # 3 mechanisms
    nmap = {n.get("id"): n.get("name", n.get("id")) for n in parts["nodes"]}
    A("## 3 · 关联机制")
    A("")
    for i, m in enumerate(parts["mechs"]):
        A(f"### 3.{i + 1} {m.get('title', '')} `{m.get('type', '')}`")
        A("")
        A(str(m.get("body", "")).strip())
        A("")
        chain = m.get("chain", [])
        names = [nmap.get(cid, cid) for cid in chain]
        if names:
            A(" → ".join(f"`{x}`" for x in names))
            A("")
    A("### 关键关系一览")
    A("")
    for r in parts["rels"]:
        A(f"- **{nmap.get(r.get('from'), r.get('from'))} → {nmap.get(r.get('to'), r.get('to'))}**（{r.get('type', '')}）：{r.get('text', '')}")
    A("")

    # 4 path
    A("## 4 · 行动路径")
    A("")
    stages = sorted(parts["path"], key=lambda s: str(s.get("stage", "")))
    for s in stages:
        A(f"### 阶段 {s.get('stage', '')} · {s.get('title', '')}")
        A("")
        A(f"- **时间**：{s.get('time', '')}")
        A(f"- **目标**：{s.get('goal', '')}")
        A("- **这一阶段要搞懂**：")
        for x in s.get("learn", []):
            A(f"  - {x}")
        A(f"- **动手做**：{s.get('do', '')}")
        A("- **过关自测**：")
        for x in s.get("check", []):
            A(f"  - {x}")
        A("")
    A("### 先别学，以后再说")
    A("")
    if parts["skip"]:
        for s in parts["skip"]:
            A(f"- **{s.get('item', '')}**：{s.get('reason', '')}")
    else:
        A("- 无")
    A("")
    A("### 这次地图还没回答的问题")
    A("")
    if parts["qs"]:
        for q in parts["qs"]:
            A(f"- {q}")
    else:
        A("- 无（本次范围内的问题均已有答案）")
    A("")
    A("---")
    A("")
    A("*由 knowledge-atlas 生成；同目录 `map.json` 为数据源，改动后重新构建即可同步更新 HTML 与本文。*")
    A("")
    return "\n".join(L)


# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser(description="Build knowledge map HTML + Markdown from map.json")
    ap.add_argument("--data", required=True, help="path to map.json")
    ap.add_argument("--out", required=True, help="output directory")
    args = ap.parse_args()

    data_path = Path(args.data).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve()

    if not data_path.exists():
        print(f"[ERROR] 找不到数据文件：{data_path}")
        return 2
    if not TEMPLATE.exists():
        print(f"[ERROR] 找不到模板：{TEMPLATE}")
        return 2
    try:
        raw = data_path.read_text(encoding="utf-8")
        d = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"[ERROR] JSON 解析失败：{e}")
        return 2

    parts = validate(d)
    if errors:
        print(f"[ERROR] 校验未通过，共 {len(errors)} 处：")
        for e in errors:
            print(f"  - {e}")
        if warnings:
            print(f"[WARN] 另有 {len(warnings)} 条提示：")
            for w in warnings:
                print(f"  - {w}")
        return 1

    tpl = TEMPLATE.read_text(encoding="utf-8")
    if PLACEHOLDER not in tpl or TITLE_TOKEN not in tpl:
        print("[ERROR] 模板缺少数据/标题占位符，模板可能被改动")
        return 2

    payload = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = tpl.replace(TITLE_TOKEN, html.escape(str(d.get("title", "知识地图"))), 1)
    page = page.replace(PLACEHOLDER, payload, 1)

    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / "index.html"
    md_path = out_dir / "map.md"
    html_path.write_text(page, encoding="utf-8")
    md_path.write_text(to_markdown(d, parts), encoding="utf-8")

    print(f"[OK] 校验通过：{len(parts['nodes'])} 个概念 / {len(parts['branches'])} 个分支 / {len(parts['rels'])} 条关系 / {len(parts['mechs'])} 个机制 / {len(parts['path'])} 个阶段")
    print(f"[OK] 已生成 {html_path} ({html_path.stat().st_size / 1024:.1f} KB)")
    print(f"[OK] 已生成 {md_path} ({md_path.stat().st_size / 1024:.1f} KB)")
    if warnings:
        print(f"[WARN] {len(warnings)} 条建议：")
        for w in warnings:
            print(f"  - {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
