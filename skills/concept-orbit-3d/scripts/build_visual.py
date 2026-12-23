#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""concept-orbit-3d builder: inline three.js + OrbitControls + scene.js into one offline HTML.

Usage:
  python3 build_visual.py --scene path/to/scene.js --out path/to/out_dir [--title "..."]
"""
import argparse
import hashlib
import html
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS = SKILL_DIR / "assets"
TEMPLATE = ASSETS / "template.html"
THREE = ASSETS / "three.min.js"
ORBIT = ASSETS / "OrbitControls.js"

P_THREE = "/*__THREE__*/"
P_ORBIT = "/*__ORBIT__*/"
P_VISUAL = "/*__VISUAL__*/"
P_TITLE = "__TITLE__"


# 仓库不内置 ~600KB 的 three.js 压缩包；首次构建时按版本号拉取并缓存到 assets/
VENDOR = {
    THREE: [
        "https://unpkg.com/three@0.128.0/build/three.min.js",
        "https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js",
    ],
    ORBIT: [
        "https://unpkg.com/three@0.128.0/examples/js/controls/OrbitControls.js",
        "https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js",
    ],
}

# 固定版本的 SHA-256：下载（或已缓存的 assets 文件）必须与之一致，防止 CDN 被替换或缓存被篡改
EXPECTED_SHA256 = {
    THREE: "9274bbcec8d96168626c732b5d31c775aa8cfb7eaa0599bec0c175908a2c1ce2",
    ORBIT: "02bb4ade710f3e607329e37a21f098bc3ac70eb6e33daf8a65e79f4db785e7b2",
}


def fail(msg):
    print(f"[ERROR] {msg}")
    return 1


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_vendor():
    """下载缺失的 three.js / OrbitControls（带缓存，只需联网一次），并做 SHA-256 固定校验。"""
    for dest, urls in VENDOR.items():
        expect = EXPECTED_SHA256[dest]
        if dest.exists() and dest.stat().st_size > 1000:
            if sha256_of(dest) == expect:
                continue
            print(f"[WARN] 缓存文件 {dest.name} 的 SHA-256 与预期不符，将重新下载")
            dest.unlink()
        ok = False
        for url in urls:
            try:
                print(f"[..] 首次构建，正在下载 {dest.name} <- {url}")
                req = urllib.request.Request(url, headers={"User-Agent": "concept-orbit-3d-builder"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = r.read()
                if len(data) < 1000:
                    raise ValueError("downloaded file too small")
                got = hashlib.sha256(data).hexdigest()
                if got != expect:
                    raise ValueError(f"SHA-256 mismatch: got {got}, expected {expect}")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
                ok = True
                break
            except Exception as e:  # noqa: BLE001
                print(f"[WARN] 下载失败（{url}）：{e}")
        if not ok:
            raise RuntimeError(
                f"缺少 {dest.name} 且下载/校验失败。请手动下载 three@0.128.0 的对应文件放到：{dest}\n"
                f"（文件 SHA-256 应为 {expect}）"
            )


def main():
    ap = argparse.ArgumentParser(description="Build a self-contained 3D visual explainer HTML")
    ap.add_argument("--scene", required=True, help="path to scene.js (defines window.VISUAL)")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--title", default="", help="optional page title override")
    args = ap.parse_args()

    scene_path = Path(args.scene).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve()

    if not TEMPLATE.exists():
        return fail(f"找不到文件：{TEMPLATE}")
    try:
        ensure_vendor()
    except RuntimeError as e:
        return fail(str(e))

    scene = scene_path.read_text(encoding="utf-8")
    problems = []
    if "window.VISUAL" not in scene and "VISUAL =" not in scene:
        problems.append("scene.js 里没有定义 window.VISUAL")
    if "scenes" not in scene:
        problems.append("scene.js 里没有 scenes 数组")
    if "build" not in scene:
        problems.append("scene.js 里没有出现任何 build(g) 函数")
    if problems:
        for p in problems:
            print(f"[ERROR] {p}")
        return 1

    # JS 语法检查（有 node 时）
    if shutil.which("node"):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(scene)
            tmp = f.name
        try:
            r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
            if r.returncode != 0:
                print("[ERROR] scene.js 语法检查未通过：")
                print(r.stderr.strip()[:1200])
                return 1
        finally:
            Path(tmp).unlink(missing_ok=True)
    else:
        print("[WARN] 未找到 node，跳过 JS 语法预检（若页面空白，请检查 scene.js 语法）")

    if "</script" in scene.lower():
        print("[WARN] scene.js 中包含 </script 字样，已自动转义")

    tpl = TEMPLATE.read_text(encoding="utf-8")
    for ph in (P_THREE, P_ORBIT, P_VISUAL, P_TITLE):
        if ph not in tpl:
            return fail(f"模板缺少占位符 {ph}，模板可能被改动")

    title = args.title.strip()
    if not title:
        m = re.search(r"title\s*:\s*['\"]([^'\"]+)['\"]", scene)
        title = m.group(1) if m else "知识可视化"

    def safe_js(s):
        return s.replace("</script", "<\\/script")

    page = tpl.replace(P_TITLE, html.escape(title), 1)
    page = page.replace(P_THREE, safe_js(THREE.read_text(encoding="utf-8")), 1)
    page = page.replace(P_ORBIT, safe_js(ORBIT.read_text(encoding="utf-8")), 1)
    page = page.replace(P_VISUAL, safe_js(scene), 1)

    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / "index.html"
    html_path.write_text(page, encoding="utf-8")

    # 保留可编辑的 scene.js 副本，便于之后改场景重构建
    dest_scene = out_dir / "scene.js"
    if dest_scene.resolve() != scene_path:
        shutil.copyfile(scene_path, dest_scene)

    n_scenes = len(re.findall(r"tab\s*:", scene)) or len(re.findall(r"title\s*:", scene))
    print(f"[OK] 已生成 {html_path} ({html_path.stat().st_size / 1024:.0f} KB，单文件离线可用)")
    print(f"[OK] 场景源文件 {dest_scene}（约 {n_scenes} 幕）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
