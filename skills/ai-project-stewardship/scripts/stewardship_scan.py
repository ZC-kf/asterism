#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ai-project-stewardship — 项目体检扫描器（stewardship_scan.py）

只回答一个问题：这个项目在「长期用 AI 迭代」这件事上，哪里在漏血？
纯 Python 标准库（3.8+），跨平台，不联网，不改任何文件（除非你给 --md / --json）。

用法:
    python stewardship_scan.py [PROJECT] [--md report.md] [--json report.json]
                               [--max-lines 300] [--top 10] [--quiet]

输出:
    - 终端 Markdown 体检报告（可读）
    - 可选写入 .md / .json 报告文件
退出码: 0 成功；2 路径无效。

注意: 全部指标都是启发式（heuristic），用于排优先级，不是质量判决。
     分数是仪表，证据才是结论。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

VERSION = "2.2.1"
SCHEMA = 2

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "env", "node_modules", "__pycache__",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox", ".eggs", "dist", "build",
    "out", ".next", ".nuxt", ".svelte-kit", "target", "coverage", ".coverage",
    ".idea", ".vscode", ".gradle", ".cache", "vendor", "Pods", ".dart_tool",
    "site-packages", ".hermes", ".agents", ".worktrees",
}
CODE_EXT = {
    ".py", ".pyw", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte",
    ".go", ".rs", ".java", ".kt", ".kts", ".cs", ".c", ".cc", ".cpp", ".h", ".hpp",
    ".rb", ".php", ".swift", ".m", ".mm", ".sh", ".bash", ".ps1", ".bat", ".cmd",
    ".sql", ".html", ".htm", ".css", ".scss", ".less", ".lua", ".r", ".dart",
}
DOC_EXT = {".md", ".markdown", ".txt", ".rst", ".adoc"}
SKIP_FILES = {
    "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "uv.lock", "poetry.lock",
    "Cargo.lock", "go.sum", "composer.lock", "Pipfile.lock", "flake.lock",
}
MAX_READ_BYTES = 2_000_000
DUP_WINDOW = 8
DUP_MAX_LINES = 250_000

LINT_CONFIG_NAMES = {
    "eslint.config.js", "eslint.config.mjs", "eslint.config.cjs", "eslint.config.ts",
    "biome.json", "biome.jsonc", "ruff.toml", ".ruff.toml", ".flake8", ".pylintrc",
    "pylintrc", ".golangci.yml", ".golangci.yaml", "golangci.yml", "golangci.yaml",
    ".rubocop.yml", ".swiftlint.yml", "swiftlint.yml", ".stylelintrc",
    ".stylelintrc.json", ".stylelintrc.js", ".stylelintrc.yml",
    ".pre-commit-config.yaml", ".pre-commit-config.yml", "clippy.toml",
    "phpstan.neon", "phpstan.neon.dist", "psalm.xml", ".solhint.json", "detekt.yml",
    ".shellcheckrc", ".hadolint.yaml",
}
LINT_CFG_TOKENS = ("[tool.ruff", "[tool.flake8", "[flake8", "[tool.pylint", "[pylint",
                   "[tool.mypy", "[mypy", "ruff check", "flake8", "pylint")
E2E_TOKENS = ("e2e", "end2end", "end-to-end", "smoke", "acceptance")

DATE_RE = re.compile(r"(?<!\d)20\d{2}[-/.年]\d{1,2}(?:[-/.月]\d{1,2})?")
TODO_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")
TEST_NAME_RE = re.compile(r"(^test_.*|.*_test\.[A-Za-z0-9]+$|.*\.(test|spec)\.[A-Za-z0-9]+$)")
BASELINE_TAG_RE = re.compile(r"(^|[-_/])(good|baseline)([-_/]|$)|stewardship-baseline", re.I)


# ──────────────────────────────────────────────────────────────────────────────
# helpers
# ──────────────────────────────────────────────────────────────────────────────

def _git(root: Path, *args: str, timeout: int = 20):
    try:
        p = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True,
            timeout=timeout, encoding="utf-8", errors="replace",
        )
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except Exception as exc:  # noqa: BLE001
        return 1, "", str(exc)


def _sanitize_remote(url: str) -> str:
    return re.sub(r"//[^/@\s]+@", "//", url or "")


def _comment_style(ext: str):
    """Return (line_prefixes, has_block_comment)."""
    if ext in (".py", ".pyw", ".sh", ".bash", ".ps1", ".r", ".rb"):
        return ("#",), False
    if ext in (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".java", ".kt", ".kts",
               ".cs", ".c", ".cc", ".cpp", ".h", ".hpp", ".go", ".rs", ".swift",
               ".m", ".mm", ".dart", ".scss", ".less", ".css"):
        return ("//",), True
    if ext == ".sql":
        return ("--",), True
    if ext in (".html", ".htm", ".vue", ".svelte"):
        return ("<!--",), False
    if ext in (".bat", ".cmd"):
        return ("REM ", "rem ", "::"), False
    if ext == ".php":
        return ("//", "#"), True
    if ext == ".lua":
        return ("--",), False
    return (), False


def _is_test_path(rel: str) -> bool:
    parts = rel.replace("\\", "/").lower().split("/")
    if any(p in ("test", "tests", "__tests__", "spec", "specs", "e2e") for p in parts[:-1]):
        return True
    return bool(TEST_NAME_RE.match(parts[-1]))


def _load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


# ──────────────────────────────────────────────────────────────────────────────
# scan
# ──────────────────────────────────────────────────────────────────────────────

_SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def _collect_hot_files(root: Path, window: int = 60, top: int = 5) -> dict:
    """Churn hotspots: files changed most often in the last *window* commits."""
    rc, out, _ = _git(root, "log", "-n", str(window), "--name-only", "--pretty=format:%H")
    if rc != 0 or not out:
        return {"window": window, "commits": 0, "files": []}
    blocks: list[set] = []
    for line in out.splitlines():
        s = line.strip()
        if not s:
            continue
        if _SHA_RE.match(s):
            blocks.append(set())
        elif blocks and Path(s).suffix.lower() in CODE_EXT:
            blocks[-1].add(s)
    counts: dict[str, int] = {}
    for files in blocks:
        for nm in files:
            counts[nm] = counts.get(nm, 0) + 1
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
    return {
        "window": window, "commits": len(blocks),
        "files": [{"path": k, "commits": v} for k, v in items],
    }


def _detect_lint(root: Path) -> str | None:
    """Return a lint/static-check config name when the repo has one (root-level heuristic)."""
    try:
        names = {e.name for e in root.iterdir() if e.is_file()}
    except OSError:
        return None
    for n in sorted(names):
        if n in LINT_CONFIG_NAMES or n.startswith(".eslintrc"):
            return n
    for cfg in ("pyproject.toml", "setup.cfg", "tox.ini"):
        if cfg in names:
            try:
                txt = (root / cfg).read_text(encoding="utf-8", errors="ignore").lower()
            except OSError:
                continue
            if any(tok in txt for tok in LINT_CFG_TOKENS):
                return cfg
    if "package.json" in names:
        data = _load_json(root / "package.json")
        if isinstance(data, dict):
            scripts = data.get("scripts") or {}
            if "eslintConfig" in data or any("lint" in str(k).lower() for k in scripts):
                return "package.json"
    return None


def collect_git(root: Path) -> dict:
    g = {
        "is_repo": (root / ".git").exists(),
        "branch": None, "head": None, "last_commit": None, "dirty": None,
        "tags": [], "tag_count": 0, "baseline_tag": None, "remote": None,
        "hot_window": 60, "hot_commits": 0, "hot_files": [],
    }
    if not g["is_repo"]:
        rc, out, _ = _git(root, "rev-parse", "--is-inside-work-tree")
        g["is_repo"] = rc == 0 and out.strip() == "true"
    if not g["is_repo"]:
        return g
    rc, out, _ = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
    g["branch"] = out or None
    rc, out, _ = _git(root, "rev-parse", "--short", "HEAD")
    g["head"] = out or None
    rc, out, _ = _git(root, "log", "-1", "--format=%cI")
    g["last_commit"] = out or None
    rc, out, _ = _git(root, "status", "--porcelain")
    g["dirty"] = len([ln for ln in out.splitlines() if ln.strip()]) if rc == 0 else None
    rc, out, _ = _git(root, "tag", "--list")
    tags = [t.strip() for t in out.splitlines() if t.strip()] if rc == 0 else []
    g["tag_count"] = len(tags)
    g["tags"] = tags[-8:]
    for t in reversed(tags):
        if BASELINE_TAG_RE.search(t):
            g["baseline_tag"] = t
            break
    rc, out, _ = _git(root, "remote", "get-url", "origin")
    g["remote"] = _sanitize_remote(out) if rc == 0 and out else None
    hot = _collect_hot_files(root)
    g["hot_window"], g["hot_commits"], g["hot_files"] = hot["window"], hot["commits"], hot["files"]
    return g


def _find_doc(root: Path, names) -> str | None:
    """Find a file whose lowercase name is in *names*, near the root first."""
    roots = [root, root / "docs", root / "docs" / "stewardship", root / ".github"]
    wanted = {n.lower() for n in names}
    for d in roots:
        try:
            if not d.is_dir():
                continue
            for f in sorted(d.iterdir()):
                if f.is_file() and f.name.lower() in wanted:
                    return f.relative_to(root).as_posix()
        except OSError:
            continue
    return None


def collect_docs(root: Path) -> dict:
    readme = _find_doc(root, ["README.md", "README_zh.md", "README.rst", "README.txt"])
    status_card = _find_doc(root, ["STATUS-CARD.md", "STATUS_CARD.md", "STATUSCARD.md"])
    vision = _find_doc(root, ["VISION.md"])
    agents_file = _find_doc(root, ["AGENTS.md", ".hermes.md", "HERMES.md"])
    acceptance = _find_doc(root, ["ACCEPTANCE.md", "验收清单.md", "ACCEPTANCE.txt"])
    changelog = _find_doc(root, ["CHANGELOG.md", "CHANGES.md", "HISTORY.md"])
    mentions = False
    if agents_file:
        try:
            txt = (root / agents_file).read_text(encoding="utf-8", errors="ignore").lower()
            mentions = "stewardship" in txt
        except OSError:
            pass
    return {
        "readme": readme, "status_card": status_card, "vision": vision, "agents": agents_file,
        "agents_mentions_stewardship": mentions, "acceptance": acceptance,
        "changelog": changelog,
    }


def _analyze_code_file(text: str, ext: str) -> dict:
    """Count LOC + comment heuristics for one source file."""
    lines = text.splitlines()
    prefixes, has_block = _comment_style(ext)
    non_empty = 0
    comment = dated = commented_code = todo = 0
    in_block = False
    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        non_empty += 1
        is_comment = False
        body = ""
        if has_block and in_block:
            is_comment = True
            if "*/" in s:
                in_block = False
        elif has_block and s.startswith("/*"):
            is_comment = True
            body = s[2:].strip()
            if "*/" not in s:
                in_block = True
        elif prefixes and s.startswith(prefixes):
            for pre in prefixes:
                if s.startswith(pre):
                    is_comment = True
                    body = s[len(pre):].strip()
                    break
        elif ext in (".html", ".htm", ".vue", ".svelte") and "<!--" in s:
            is_comment = True
            body = s[s.find("<!--") + 4:].strip()
        if is_comment:
            comment += 1
            if DATE_RE.search(s):
                dated += 1
            if TODO_RE.search(s):
                todo += 1
            if (len(body) >= 6 and not body.startswith("!")
                    and any(ch in body for ch in "=({;") and not body.lower().startswith(("noqa", "type:"))):
                commented_code += 1
        elif TODO_RE.search(s):
            todo += 1
    return {
        "lines": non_empty, "raw_lines": len(lines), "comment": comment,
        "dated": dated, "commented_code": commented_code, "todo": todo,
    }


def scan_project(root: Path, max_lines: int = 300, top: int = 10) -> dict:
    root = Path(root).resolve()
    git = collect_git(root)
    docs = collect_docs(root)

    code_files = []
    doc_lines = 0
    doc_count = 0
    skipped_big = []
    dup_counts: dict[int, int] = {}
    dup_analyzed = 0
    dup_capped = False

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in SKIP_DIRS and not d.startswith(".") and not os.path.islink(os.path.join(dirpath, d))
        )
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            rel = p.relative_to(root).as_posix()
            low = fn.lower()
            ext = p.suffix.lower()
            if low in SKIP_FILES or low.startswith("~$") or low.endswith((".min.js", ".min.css", ".map")):
                continue
            try:
                size = p.stat().st_size
            except OSError:
                continue
            if size > MAX_READ_BYTES:
                skipped_big.append({"path": rel, "kb": round(size / 1024)})
                continue
            if ext in CODE_EXT:
                try:
                    text = p.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                st = _analyze_code_file(text, ext)
                if st["lines"] == 0:
                    continue
                st["path"] = rel
                st["test"] = _is_test_path(rel)
                code_files.append(st)
                # duplicate windows (bounded)
                if not dup_capped:
                    norms = [" ".join(ln.split()) for ln in text.splitlines() if ln.strip()]
                    if dup_analyzed + len(norms) > DUP_MAX_LINES:
                        dup_capped = True
                    else:
                        dup_analyzed += len(norms)
                        for i in range(0, len(norms) - DUP_WINDOW + 1):
                            window = "\x1f".join(norms[i:i + DUP_WINDOW])
                            h = int.from_bytes(hashlib.blake2b(window.encode("utf-8"), digest_size=8).digest(), "big")
                            dup_counts[h] = dup_counts.get(h, 0) + 1
            elif ext in DOC_EXT:
                try:
                    with open(p, "r", encoding="utf-8", errors="ignore") as fh:
                        doc_lines += sum(1 for _ in fh)
                    doc_count += 1
                except OSError:
                    continue

    code_lines = sum(f["lines"] for f in code_files)
    test_files = [f for f in code_files if f["test"]]
    test_lines = sum(f["lines"] for f in test_files)
    e2e_files = [f for f in test_files
                 if any(tok in f["path"].lower() for tok in E2E_TOKENS)]
    lint_cfg = _detect_lint(root)
    comment_lines = sum(f["comment"] for f in code_files)
    dated = sum(f["dated"] for f in code_files)
    commented_code = sum(f["commented_code"] for f in code_files)
    todo = sum(f["todo"] for f in code_files)

    over = [f for f in code_files if f["lines"] > max_lines]
    over.sort(key=lambda x: -x["lines"])
    largest = sorted(code_files, key=lambda x: -x["lines"])[:top]

    dup_blocks = sum(c - 1 for c in dup_counts.values() if c >= 2) if dup_analyzed else 0
    dup_groups = sum(1 for c in dup_counts.values() if c >= 2) if dup_analyzed else 0

    m = {
        "project": {"name": root.name, "root": str(root)},
        "git": git,
        "docs": docs,
        "files": {
            "code_files": len(code_files), "code_lines": code_lines,
            "doc_files": doc_count, "doc_lines": doc_lines,
            "over_max_count": len(over),
            "over_max": [{"path": f["path"], "lines": f["lines"]} for f in over[:top]],
            "largest_files": [{"path": f["path"], "lines": f["lines"]} for f in largest],
            "skipped_big": skipped_big[:top],
        },
        "comments": {
            "comment_lines": comment_lines,
            "comment_ratio": round(comment_lines / code_lines, 3) if code_lines else 0.0,
            "dated": dated, "commented_code": commented_code, "todo": todo,
        },
        "tests": {
            "test_files": len(test_files), "test_lines": test_lines,
            "ratio": round(test_lines / code_lines, 3) if code_lines else 0.0,
            "e2e": len(e2e_files) > 0, "e2e_files": [f["path"] for f in e2e_files[:top]],
        },
        "gates": {"lint": lint_cfg},
        "duplication": {
            "blocks": dup_blocks, "groups": dup_groups,
            "lines_est": dup_blocks * DUP_WINDOW, "analyzed_lines": dup_analyzed,
            "capped": dup_capped,
        },
        "limits": {"max_lines": max_lines, "dup_window": DUP_WINDOW},
    }
    m["score"] = compute_scores(m)
    m["findings"] = build_findings(m)
    m["generated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    m["scanner"] = {"name": "stewardship_scan", "version": VERSION, "schema": SCHEMA}
    return m


# ──────────────────────────────────────────────────────────────────────────────
# score + findings
# ──────────────────────────────────────────────────────────────────────────────

SEV_ORDER = {"P0": 0, "P1": 1, "P2": 2}


def compute_scores(m: dict) -> dict:
    g, d, t, f, c, dup = m["git"], m["docs"], m["tests"], m["files"], m["comments"], m["duplication"]
    max_lines = m["limits"]["max_lines"]

    baseline = 0
    if g["is_repo"]:
        baseline += 8
        if g["baseline_tag"]:
            baseline += 10
        if g["dirty"] == 0:
            baseline += 4
        elif g["dirty"] is not None and g["dirty"] <= 10:
            baseline += 2
    if d["acceptance"]:
        baseline += 3
    baseline = min(25, baseline)

    docs = 0
    if d["status_card"]:
        docs += 8
    if d.get("vision"):
        docs += 4
    if d["agents"]:
        docs += 5 if d["agents_mentions_stewardship"] else 3
    if d["readme"]:
        docs += 3
    docs = min(20, docs)

    verification = 0
    if t["test_files"] >= 5:
        verification = 12
    elif t["test_files"] >= 1:
        verification = 8
    if t["test_files"] > 0 and t["ratio"] >= 0.03:
        verification += 4
    if m["gates"]["lint"]:
        verification += 4
    verification = min(20, verification)

    pen = min(12, f["over_max_count"] * 4)
    biggest = f["largest_files"][0]["lines"] if f["largest_files"] else 0
    if biggest > 1000:
        pen += 4
    elif biggest > 600:
        pen += 2
    if dup["blocks"] > 0:
        pen += 4
    hot = g.get("hot_files") or []
    if hot and (g.get("hot_commits") or 0) >= 10 and hot[0]["commits"] / g["hot_commits"] >= 0.5:
        pen += 3
    bloat = max(0, 20 - pen)

    hp = 0
    if c["dated"] > 0:
        hp += 4
    if c["commented_code"] > 0:
        hp += 4
    kloc = max(1.0, f["code_lines"] / 1000.0)
    if c["todo"] / kloc > 2:
        hp += 3
    if c["comment_ratio"] > 0.30:
        hp += 2
    hygiene = max(0, 15 - hp)

    dims = {"baseline": baseline, "docs": docs, "verification": verification,
            "bloat": bloat, "hygiene": hygiene}
    total = sum(dims.values())
    grade = "A" if total >= 85 else "B" if total >= 70 else "C" if total >= 50 else "D"
    stage = "健康" if total >= 85 else "良好" if total >= 70 else "待整理" if total >= 50 else "要止血"
    return {"total": total, "grade": grade, "stage": stage, "dimensions": dims,
            "max": {"baseline": 25, "docs": 20, "verification": 20, "bloat": 20, "hygiene": 15}}


def build_findings(m: dict) -> list[dict]:
    g, d, t, f, c, dup = m["git"], m["docs"], m["tests"], m["files"], m["comments"], m["duplication"]
    gates = m.get("gates") or {}
    out: list[dict] = []

    def add(fid, sev, title, evidence, fix):
        out.append({"id": fid, "severity": sev, "title": title, "evidence": evidence, "fix": fix})

    if not g["is_repo"]:
        add("no-git", "P0", "没有版本控制：改坏了回不去",
            "未发现 .git；也无基线 tag",
            "先 `git init` 并提交首个基线，或至少复制一份基线备份；再写 5–10 条可跑验收（Step 1）")
    else:
        if not g["baseline_tag"]:
            add("no-baseline-tag", "P0", "没有基线 tag：好状态没被冻结",
                f"共 {g['tag_count']} 个 tag，没有 good-*/baseline* 形状的基线",
                "确认当前可用状态后打 tag（如 `git tag good-v1`），并配验收清单；之后变差就回滚到它")
        if g["dirty"] == 0:
            pass
        elif g["dirty"] is not None and g["dirty"] > 0:
            sev = "P0" if g["dirty"] > 20 else "P1"
            add("dirty-worktree", sev, "工作区有未提交改动：没有干净的回滚点",
                f"git status 有 {g['dirty']} 项改动",
                "先提交或暂存（stash）到一个可回滚状态，再开新一轮工单")
    if t["test_files"] == 0:
        add("no-tests", "P0", "没有任何测试文件：验收只能靠感觉",
            f"{f['code_files']} 个代码文件 / {f['code_lines']} 行，测试文件 0",
            "先补 5–10 条冒烟验收（启动、关键流程、预期输出），再做减法轮/大改")
    if not d["status_card"]:
        add("no-status-card", "P1", "没有现状卡：下一任模型只能读聊天记录",
            "未找到 STATUS-CARD.md（根 / docs / docs/stewardship）",
            "按 templates/status-card.md 写 ≤1 屏：目标 / 怎么跑 / 结构 / 禁区 / 已知坑 / 交接")
    if not d.get("vision"):
        add("no-vision", "P1", "没有北极星（VISION.md）：原则和禁区没写下来",
            "未找到 VISION.md（根 / docs / docs/stewardship）",
            "按 templates/vision.md 写 3–5 条原则 + 禁区 + 诱惑测试，每条指一次真实提交；审查改动时逐条对照")
    if not d["agents"] or not d["agents_mentions_stewardship"]:
        add("no-agents-rules", "P1", "项目里没有长期维护规则（AGENTS.md）",
            "未发现 AGENTS.md/.hermes.md，或其中未提 ai-project-stewardship",
            "把 templates/house-rules.md 贴进 AGENTS.md，或运行 stewardship_embed.py 自动写入维护段")
    if not d["acceptance"]:
        add("no-acceptance", "P1", "没有验收清单",
            "未找到 ACCEPTANCE.md / 验收清单.md",
            "按 templates/acceptance.md 写 5–10 条可判定的验收项（命令/输出/截图）")
    if gates.get("lint") is None and f["code_files"] > 0:
        add("no-lint-gate", "P2", "没有 lint / 静检配置：能确定性检查的还在靠 AI 自觉",
            "根目录未发现 eslint / ruff / biome / golangci / rubocop / pre-commit 等配置",
            "让 AI 配一套 lint 并把单文件行数上限写进去（保存/提交前自动跑）；见 references/gates.md")
    if t["test_files"] > 0 and not t.get("e2e"):
        add("no-e2e", "P2", "没有端到端（E2E）验收：只有单测时别全信 AI 自写的那份",
            f"{t['test_files']} 个测试文件都不在 e2e / smoke / acceptance 命名下",
            "补 1–2 条从用户入口走到尾的 E2E；单测挂了先分清是代码错还是测试错（AI 会顺手改测试让它过）")
    hot = g.get("hot_files") or []
    hot_commits = g.get("hot_commits") or 0
    if hot and hot_commits >= 10 and hot[0]["commits"] / hot_commits >= 0.4:
        add("hot-file", "P2",
            f"热点文件 {hot[0]['path']}：近 {hot_commits} 次提交里被改 {hot[0]['commits']} 次",
            "并行多线最容易在它上面撞车（改动越集中，冲突越贵）",
            "重新评估模块边界并拆分，或把它冻成接口、单列工单 + 独立验收")
    if f["over_max_count"] > 0:
        add("over-max-files", "P1", f"{f['over_max_count']} 个文件超过 {m['limits']['max_lines']} 行",
            "；".join(f"{x['path']}({x['lines']})" for x in f["over_max"][:5]),
            "开一个「减法轮」：拆分/删除/合并，净删行数 > 0；一次只动 1–2 个文件")
    if f["largest_files"] and f["largest_files"][0]["lines"] > 1000:
        big = f["largest_files"][0]
        add("giant-file", "P1", f"最大文件 {big['lines']} 行：模型很难整读",
            big["path"], "按职责拆模块，或整文件按 spec 重写（不要在上面继续叠补丁）")
    if c["dated"] > 0:
        add("dated-comments", "P1", f"注释里有 {c['dated']} 处日期/版本痕迹",
            "注释中的日期多半是修改史，会过期、会和新代码打架",
            "删掉日期/版本注释；历史交给 git，不进代码")
    if c["commented_code"] > 0:
        add("commented-code", "P1", f"疑似 {c['commented_code']} 行被注释掉的代码",
            "注释里出现 `=`/`(`/`;` 等代码形状",
            "直接删掉（git 里有历史），注释只写 why")
    if dup["blocks"] > 0:
        add("duplicates", "P1", f"疑似重复代码块：约 {dup['lines_est']} 行（{dup['groups']} 组）",
            f"{DUP_WINDOW} 行滑窗重复；分析 {dup['analyzed_lines']} 行",
            "合并到一处，只留一个事实来源；放进减法轮")
    if c["comment_ratio"] > 0.30:
        add("comment-heavy", "P2", f"注释占比 {c['comment_ratio']:.0%}：偏高",
            f"{c['comment_lines']} / {f['code_lines']} 行",
            "注释只写 why；能靠命名说清的就删注释")
    kloc = max(1.0, f["code_lines"] / 1000.0)
    if c["todo"] / kloc > 2:
        add("todo-high", "P2", f"TODO/FIXME 偏多：{c['todo']} 处",
            f"约 {c['todo'] / kloc:.1f} / KLOC",
            "把 TODO 变成工单或删掉；代码里不留待办")
    if not d["readme"]:
        add("no-readme", "P2", "没有 README", "根目录未找到 README",
            "写 5 行：这是什么 / 怎么跑 / 从哪读起")
    out.sort(key=lambda x: (SEV_ORDER.get(x["severity"], 9), x["id"]))
    return out


# ──────────────────────────────────────────────────────────────────────────────
# markdown
# ──────────────────────────────────────────────────────────────────────────────

def render_markdown(m: dict) -> str:
    s = m["score"]
    g = m["git"]
    f = m["files"]
    c = m["comments"]
    t = m["tests"]
    d = m["docs"]
    dup = m["duplication"]

    L: list[str] = []
    L.append(f"# 项目体检报告 — {m['project']['name']}")
    L.append("")
    L.append(f"生成时间：{m['generated_at']} ｜ 扫描器：stewardship_scan v{m['scanner']['version']} ｜ 路径：`{m['project']['root']}`")
    L.append("")
    L.append(f"## 评分：**{s['total']} / 100**（{s['grade']} · {s['stage']}）")
    L.append("")
    L.append("| 维度 | 得分 | 满分 | 说明 |")
    L.append("|---|---:|---:|---|")
    names = {"baseline": "基线与回滚", "docs": "文档与交接", "verification": "验证",
             "bloat": "防膨胀", "hygiene": "注释卫生"}
    for k, label in names.items():
        L.append(f"| {label} | {s['dimensions'][k]} | {s['max'][k]} | |")
    L.append("")
    L.append("> 分数是启发式仪表盘，不是质量判决；分数低 ≠ 项目坏，只说明「长期维护制度」缺口大。请以「痛点清单」的证据为准。")
    L.append("")
    L.append("## 基础信息")
    L.append("")
    L.append("| 项 | 值 |")
    L.append("|---|---|")
    if g["is_repo"]:
        L.append(f"| Git | 分支 `{g['branch']}` · HEAD `{g['head']}` · 未提交 {g['dirty']} 项 |")
        L.append(f"| 最近提交 | {g['last_commit']} |")
        tags = ", ".join(g["tags"]) if g["tags"] else "（无）"
        L.append(f"| 标签（最近 {len(g['tags'])}/{g['tag_count']}） | {tags} |")
        L.append(f"| 基线 tag | {('`' + g['baseline_tag'] + '`') if g['baseline_tag'] else '**无**'} |")
        if g.get("remote"):
            L.append(f"| remote | {g['remote']} |")
    else:
        L.append("| Git | **非 git 仓库（无版本回滚点）** |")
    L.append(f"| 代码 | {f['code_files']} 个文件 / {f['code_lines']} 非空行 |")
    L.append(f"| 文档 | {f['doc_files']} 个文件 / {f['doc_lines']} 行 |")
    L.append(f"| 测试 | {t['test_files']} 个测试文件 / {t['test_lines']} 行（占代码 {t['ratio']:.1%}） |")
    lint_cfg = (m.get("gates") or {}).get("lint")
    L.append(f"| Lint / 静检 | {('`' + lint_cfg + '`') if lint_cfg else '**未发现配置**'} |")
    e2e_files = t.get("e2e_files") or []
    e2e_txt = ("有：" + "、".join(f"`{x}`" for x in e2e_files[:3])) if t.get("e2e") else "**未发现**"
    L.append(f"| 端到端测试（E2E） | {e2e_txt} |")
    L.append(f"| 注释 | {c['comment_lines']} 行（{c['comment_ratio']:.1%}）· 含日期 {c['dated']} · 疑似注释代码 {c['commented_code']} · TODO {c['todo']} |")
    L.append(f"| 疑似重复 | {dup['blocks']} 个 {DUP_WINDOW} 行块（约 {dup['lines_est']} 行，{dup['groups']} 组） |")
    L.append("")
    L.append("## 治理文件")
    L.append("")
    L.append("| 文件 | 状态 |")
    L.append("|---|---|")
    L.append(f"| README | {d['readme'] or '**缺**'} |")
    L.append(f"| 现状卡 STATUS-CARD | {d['status_card'] or '**缺**'} |")
    L.append(f"| 北极星 VISION | {d.get('vision') or '**缺**'} |")
    L.append(f"| 项目规则 AGENTS/.hermes.md | {(d['agents'] or '**缺**')}{'（已提 stewardship）' if d['agents_mentions_stewardship'] else ''} |")
    L.append(f"| 验收清单 | {d['acceptance'] or '**缺**'} |")
    L.append(f"| CHANGELOG | {d['changelog'] or '—'} |")
    L.append("")

    L.append("## 痛点清单（按优先级）")
    L.append("")
    if not m["findings"]:
        L.append("没有发现明显痛点。保持每轮工单、独立验收与减法轮节律即可。")
    else:
        L.append("| 级别 | 发现 | 证据 | 建议 |")
        L.append("|---|---|---|---|")
        for x in m["findings"]:
            ev = x["evidence"].replace("|", "\\|").replace("\n", " ")
            fx = x["fix"].replace("|", "\\|")
            L.append(f"| **{x['severity']}** | {x['title']} | {ev} | {fx} |")
    L.append("")

    if f["largest_files"]:
        L.append("## 最大代码文件（Top %d）" % len(f["largest_files"]))
        L.append("")
        L.append("| 文件 | 行数 |")
        L.append("|---|---:|")
        for x in f["largest_files"]:
            L.append(f"| `{x['path']}` | {x['lines']} |")
        L.append("")
    if f.get("skipped_big"):
        L.append("跳过的超大文件（>2MB，未计入）：" + "，".join(f"`{x['path']}`" for x in f["skipped_big"]))
        L.append("")
    hot = g.get("hot_files") or []
    if hot:
        L.append(f"## 改动热点（近 {g.get('hot_commits', 0)} 次提交）")
        L.append("")
        L.append("| 文件 | 被改次数 |")
        L.append("|---|---:|")
        for x in hot:
            L.append(f"| `{x['path']}` | {x['commits']} |")
        L.append("")
    if dup.get("capped"):
        L.append(f"> 重复检测达到 {DUP_MAX_LINES} 行上限后停止（结果偏保守）。")
        L.append("")

    L.append("## 成本与效率体检（交给 AI 跑，扫描器不算这些）")
    L.append("")
    L.append("把下面三句依次丢给项目里的编程 AI：")
    L.append("")
    L.append("```text")
    L.append("统计过去一个月我在这个代码库里所有会话的用量数据，按七天滑动窗口计算每个任务的中位成本，画成趋势图告诉我")
    L.append("扫出仓库里超过 500 行的大文件和最近冲突最多的热点文件")
    L.append("帮我给这个项目配一套 lint 自动检查规则，给每个代码文件加不超过 400 行的硬上限，并设成保存和提交前自动运行")
    L.append("```")
    L.append("")
    L.append("> 中位成本哪一周突然抬升 = 代码开始变乱的先行信号。完整配方见技能内 `references/gates.md`。")
    L.append("")

    p0 = [x for x in m["findings"] if x["severity"] == "P0"]
    if p0:
        L.append("## 下一步（先止血）")
        L.append("")
        for x in p0:
            L.append(f"- [ ] **{x['title']}** — {x['fix']}")
        L.append("")
    L.append("---")
    L.append(f"由 ai-project-stewardship 体检扫描生成（v{m['scanner']['version']}）。先看 P0，再谈优化。")
    return "\n".join(L) + "\n"


# ──────────────────────────────────────────────────────────────────────────────
# cli
# ──────────────────────────────────────────────────────────────────────────────

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="ai-project-stewardship 项目体检扫描器")
    ap.add_argument("project", nargs="?", default=".", help="项目根目录（默认当前目录）")
    ap.add_argument("--md", help="把 Markdown 报告写入此路径")
    ap.add_argument("--json", dest="json_path", help="把 JSON 指标写入此路径")
    ap.add_argument("--max-lines", type=int, default=300, help="单文件行数上限（默认 300）")
    ap.add_argument("--top", type=int, default=10, help="Top N 大文件（默认 10）")
    ap.add_argument("--quiet", action="store_true", help="只打印一行摘要")
    args = ap.parse_args(argv)

    root = Path(args.project).expanduser()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    root = root.resolve()

    t0 = time.time()
    m = scan_project(root, max_lines=args.max_lines, top=args.top)
    md = render_markdown(m)

    if args.md:
        p = Path(args.md)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(md, encoding="utf-8")
    if args.json_path:
        p = Path(args.json_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.quiet:
        print(f"[stewardship_scan] {m['project']['name']}: {m['score']['total']}/100 "
              f"({m['score']['grade']} {m['score']['stage']}), findings={len(m['findings'])}, "
              f"{time.time() - t0:.2f}s")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
