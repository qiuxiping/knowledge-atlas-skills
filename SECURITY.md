# Security Policy

## Supported versions

Only the latest commit on `main` is supported. The repository contains agent skills (Markdown, Python build scripts, HTML templates) and pre-built example pages; there is no server component.

## Reporting a vulnerability

Please report security issues **privately**, not in a public issue:

1. Open the repository's **Security** tab → **Advisories** → **Report a vulnerability**, or
2. If private reporting is not enabled, open a public issue that only asks the maintainer to enable it — do not include exploit details.

Useful reports include: a way to make the build scripts write outside `--out`, execute code from `map.json` / `scene.js`, bypass the SHA-256 check on downloaded libraries, or inject script into a generated `index.html` that survives the existing escaping.

## What the project does to reduce risk

- **Standard library only.** `scripts/build_map.py` and `scripts/build_visual.py` use Python's standard library; the only subprocess is `node --check` on a temporary copy of `scene.js` (skipped when Node.js is absent).
- **Pinned, checksum-verified downloads.** `three.js` r128 and `OrbitControls.js` are fetched on the first 3D build from unpkg / jsdelivr and verified against built-in SHA-256 hashes before being written to `assets/`. A cached file that fails the check is deleted and re-downloaded; a download that fails the check is rejected.
- **Offline output.** Generated pages make no network requests at runtime; data is embedded at build time.
- **Escaped embedding.** `map.json` and `scene.js` are embedded into HTML with `</` escaped, and user-facing strings are HTML-escaped (`esc()` / `textContent`).
- **No secrets in the repository.** No credentials, tokens or personal paths are committed; commits use a GitHub noreply address.

## Out of scope

- The schematic nature of the 3D explanations (not to scale) is documented in each scene and is not a security issue.
- Vulnerabilities in the upstream `three.js` r128 release that cannot be triggered by the bundled templates and offline scenes — please report those upstream as well.
- Findings that require the victim to build an untrusted `map.json` / `scene.js` and then open the result with a deliberately hostile payload are still interesting, but please describe the concrete payload.

## Note in Chinese

安全策略的中文要点：只在 `main` 最新提交上维护；漏洞请通过仓库 **Security → Advisories → Report a vulnerability** 私下报告，不要公开带利用细节的 issue；构建脚本只用 Python 标准库，下载的 three.js r128 与 OrbitControls 做 SHA-256 固定校验，生成的页面运行时不发任何网络请求；仓库不包含任何凭据或个人信息。
