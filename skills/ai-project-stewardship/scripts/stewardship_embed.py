#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ai-project-stewardship — 一键把长期维护制度嵌入一个项目（幂等）

做的事:
  1. 体检扫描  -> docs/stewardship/report-<date>.md / .json
  2. 现状卡    -> docs/stewardship/STATUS-CARD.md（缺才建，来自 templates/status-card.md）
  3. 北极星    -> docs/stewardship/VISION.md（缺才建，来自 templates/vision.md：原则 + 禁区）
  4. 验收清单  -> docs/stewardship/ACCEPTANCE.md（缺才建）
  5. 项目规则  -> 向 AGENTS.md（或已有 .hermes.md）追加维护段（带 marker，幂等）
  6. 可选 --copy-skill  : 把技能复制到 <项目>/.agents/skills/ai-project-stewardship/
                          （Agent Skills 通用目录；Codex/Cursor/Gemini/OpenCode/Copilot/Hermes 等都会读）
  7. 可选 --tag-baseline: git 仓库 + 工作区干净 + 无基线 tag 时，打 stewardship-baseline-<date>

只用 Python 标准库（3.8+），跨平台。

用法:
    python stewardship_embed.py [PROJECT] [--name NAME] [--date YYYY-MM-DD]
                                [--tag-baseline] [--copy-skill] [--quiet]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

try:
    from stewardship_scan import scan_project, render_markdown, collect_git, BASELINE_TAG_RE
except Exception:  # noqa: BLE001 — allows running via importlib from elsewhere
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from stewardship_scan import scan_project, render_markdown, collect_git, BASELINE_TAG_RE

VERSION = "2.2.1"
MARK_START = "<!-- ai-project-stewardship:start -->"
MARK_END = "<!-- ai-project-stewardship:end -->"


def _templates_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "templates"


def _read_template(name: str) -> str | None:
    p = _templates_dir() / name
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return None


def _fill_status_card(project_name: str, date: str, baseline: str, acceptance_path: str) -> str:
    tpl = _read_template("status-card.md")
    if not tpl:
        tpl = ("# 现状卡 — <项目名>\n\n> 更新：YYYY-MM-DD ｜ 基线：good-v1 ｜ 验收入口：`<命令或清单路径>`\n\n"
               "## 目标\n（待填）\n\n## 怎么跑\n- 启动：\n- 测试 / 验收：\n\n## 结构（≤10 行）\n- `path/` — 职责\n\n"
               "## 不能碰（禁区）\n- \n\n## 已知坑\n- \n\n## 交接（只留最近 3 条，旧的删）\n- YYYY-MM-DD：改了什么｜怎么验证｜没做什么｜关键决定\n")
    out = tpl.replace("<项目名>", project_name)
    out = out.replace("YYYY-MM-DD", date, 1) if out.count("YYYY-MM-DD") >= 1 else out
    # baseline placeholder: first occurrence of good-v1 only; 交接 line keeps YYYY-MM-DD
    out = out.replace("good-v1", baseline, 1)
    out = out.replace("<命令或清单路径>", acceptance_path)
    return out


def _acceptance_text(project_name: str, date: str) -> str:
    tpl = _read_template("acceptance.md")
    if tpl:
        return tpl.replace("<项目名>", project_name).replace("YYYY-MM-DD", date)
    return (
        f"# 验收清单（Acceptance）— {project_name}\n\n"
        f"> 版本：good-v1 ｜ 更新：{date}\n\n"
        "## 怎么验\n- 启动 / 构建：\n- 自动测试：\n- 关键路径：\n\n"
        "## 条目（5–10 条，每条可判定）\n- [ ] A1 ...\n- [ ] A2 ...\n\n"
        "## 记录\n- 日期：通过 / 失败 — 备注\n"
    )


def _vision_text(project_name: str, date: str) -> str:
    tpl = _read_template("vision.md")
    if tpl:
        return tpl.replace("<项目名>", project_name).replace("YYYY-MM-DD", date)
    return (
        f"# 北极星（VISION）— {project_name}\n\n"
        f"> 更新：{date} ｜ 这个项目拒绝变成什么：原则 + 禁区。每条指一次真实提交。\n\n"
        "## 一句话\n（待填）\n\n## 原则\n- P1 （待填）\n\n## 禁区\n- N1 （待填）\n\n"
        "## 诱惑测试\n- T1 （待填） → 拒绝 / 接受\n"
    )


def _choose_agents_file(root: Path) -> Path:
    for name in (".hermes.md", "AGENTS.md", "agents.md"):
        p = root / name
        if p.is_file():
            return p
    return root / "AGENTS.md"


def build_agents_block(date: str, report_rel: str, card_rel: str, acc_rel: str,
                       vision_rel: str = "") -> str:
    vision_line = (f"- 北极星（原则 + 禁区；改边界不明处先对照，越界就打回）：`{vision_rel}`\n"
                   if vision_rel else "")
    return (
        f"{MARK_START}\n"
        "## 长期维护协议（ai-project-stewardship）\n\n"
        "> 本项目已嵌入长期维护制度。任何开发 / 优化 / 清理轮次开工前，先加载技能 `ai-project-stewardship`\n"
        "> （读它的 `SKILL.md` 全文即可；Hermes：`skill_view(name=\"ai-project-stewardship\")`）。\n\n"
        f"- 现状卡（每轮开工先读，≤1 屏）：`{card_rel}`\n"
        f"{vision_line}"
        f"- 验收清单：`{acc_rel}`\n"
        f"- 最近体检：`{report_rel}`\n"
        "- 铁律：没有基线不开工 · 每轮一张工单（what / why / 禁区 / done）· 一轮一件事一 commit · "
        "验收者≠作者 · 只加不删=欠债 · 同一处两次不过就整块重写 · 规矩进工具不靠形容词 · "
        "北极星优先 · 少信 AI 自写单测（E2E 为准）\n"
        "- 模板与流程：技能内 `templates/round-brief.md`、`templates/house-rules.md`、"
        "`references/gates.md`、`scripts/stewardship_scan.py`\n"
        f"{MARK_END}\n"
    )


def _git(root: Path, *args: str):
    try:
        p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                           timeout=30, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except Exception as exc:  # noqa: BLE001
        return 1, "", str(exc)


def embed(root: Path, name: str | None = None, date: str | None = None,
          tag_baseline: bool = False, copy_skill: bool = False) -> dict:
    root = Path(root).resolve()
    name = name or root.name
    date = date or datetime.now().strftime("%Y-%m-%d")
    docs_dir = root / "docs" / "stewardship"
    docs_dir.mkdir(parents=True, exist_ok=True)
    res = {"root": str(root), "name": name, "date": date, "created": [], "skipped": [], "notes": []}

    # 1) scan -> report
    m = scan_project(root)
    md = render_markdown(m)
    report_md = docs_dir / f"report-{date}.md"
    report_json = docs_dir / f"report-{date}.json"
    report_md.write_text(md, encoding="utf-8")
    report_json.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    res["report_md"] = str(report_md)
    res["report_json"] = str(report_json)
    res["score"] = m["score"]["total"]
    res["grade"] = m["score"]["grade"]
    res["created"].append(str(report_md.relative_to(root).as_posix()))

    # 2) status card (create only if missing anywhere)
    existing_card = None
    for rel in ("docs/stewardship/STATUS-CARD.md", "docs/STATUS-CARD.md", "STATUS-CARD.md"):
        if (root / rel).is_file():
            existing_card = rel
            break
    # 3) acceptance (existing or create)
    existing_acc = None
    for rel in ("docs/stewardship/ACCEPTANCE.md", "docs/ACCEPTANCE.md", "ACCEPTANCE.md", "验收清单.md"):
        if (root / rel).is_file():
            existing_acc = rel
            break
    if existing_acc is None:
        acc_path = docs_dir / "ACCEPTANCE.md"
        acc_path.write_text(_acceptance_text(name, date), encoding="utf-8")
        existing_acc = acc_path.relative_to(root).as_posix()
        res["created"].append(existing_acc)
        res["notes"].append("已创建验收清单骨架：请填 5–10 条可判定条目")
    else:
        res["skipped"].append(f"acceptance exists: {existing_acc}")

    if existing_card is None:
        card_path = docs_dir / "STATUS-CARD.md"
        baseline = "未打基线 tag（Step 1 先补）"
        card_path.write_text(_fill_status_card(name, date, baseline, existing_acc), encoding="utf-8")
        existing_card = card_path.relative_to(root).as_posix()
        res["created"].append(existing_card)
        res["notes"].append("已创建现状卡骨架：请补 目标 / 怎么跑 / 结构 / 禁区 / 已知坑")
    else:
        res["skipped"].append(f"status card exists: {existing_card}")

    # 3b) vision (north star: principles + non-goals) — create only if missing
    existing_vision = None
    for rel in ("docs/stewardship/VISION.md", "VISION.md", "docs/VISION.md"):
        if (root / rel).is_file():
            existing_vision = rel
            break
    if existing_vision is None:
        vision_path = docs_dir / "VISION.md"
        vision_path.write_text(_vision_text(name, date), encoding="utf-8")
        existing_vision = vision_path.relative_to(root).as_posix()
        res["created"].append(existing_vision)
        res["notes"].append("已创建北极星骨架：请填 3–5 条原则 + 禁区（每条指一次真实提交）")
    else:
        res["skipped"].append(f"vision exists: {existing_vision}")

    # 4) AGENTS block
    agents_path = _choose_agents_file(root)
    block = build_agents_block(date, report_md.relative_to(root).as_posix(),
                               existing_card, existing_acc, existing_vision)
    if agents_path.is_file():
        old = agents_path.read_text(encoding="utf-8", errors="ignore")
    else:
        old = f"# AGENTS.md — {name}\n\n"
    if MARK_START in old:
        # replace the existing block in place (idempotent refresh)
        start = old.index(MARK_START)
        end = old.index(MARK_END, start) + len(MARK_END)
        new = old[:start] + block.rstrip("\n") + old[end:]
        res["skipped"].append("agents block already present (refreshed)")
        action = "refreshed"
    else:
        new = old.rstrip() + "\n\n" + block
        action = "appended"
    if new != old or not agents_path.is_file():
        agents_path.write_text(new.rstrip() + "\n", encoding="utf-8")
        rel_agents = agents_path.relative_to(root).as_posix()
        res["agents_file"] = rel_agents
        res["agents_action"] = action
        if action == "appended":
            res["created"].append(rel_agents)
    else:
        res["agents_file"] = agents_path.relative_to(root).as_posix()
        res["agents_action"] = "unchanged"

    # 5) optional: copy skill into project (.agents/skills — Agent Skills 通用目录)
    if copy_skill:
        src = Path(__file__).resolve().parent.parent
        dst = root / ".agents" / "skills" / "ai-project-stewardship"
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        res["skill_copy"] = dst.relative_to(root).as_posix()
        res["created"].append(res["skill_copy"] + "/")

    # 6) optional: baseline tag
    g = collect_git(root)
    if tag_baseline:
        if not g["is_repo"]:
            res["notes"].append("非 git 仓库，跳过 --tag-baseline")
        elif g["dirty"] not in (0, None):
            res["notes"].append(f"工作区有 {g['dirty']} 项改动，跳过 --tag-baseline（先提交）")
        elif g["baseline_tag"]:
            res["notes"].append(f"已有基线 tag {g['baseline_tag']}，跳过")
        else:
            tag = f"stewardship-baseline-{date.replace('-', '')}"
            rc, out, err = _git(root, "tag", "-a", tag, "-m", f"ai-project-stewardship baseline ({date})")
            if rc == 0:
                res["baseline_tag"] = tag
                res["notes"].append(f"已打基线 tag：{tag}")
            else:
                res["notes"].append(f"打 tag 失败：{err[:200]}")

    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="把 ai-project-stewardship 嵌入一个项目（幂等）")
    ap.add_argument("project", nargs="?", default=".", help="项目根目录（默认当前目录）")
    ap.add_argument("--name", help="项目名（默认目录名）")
    ap.add_argument("--date", help="日期 YYYY-MM-DD（默认今天）")
    ap.add_argument("--tag-baseline", action="store_true", help="工作区干净时打基线 tag")
    ap.add_argument("--copy-skill", action="store_true", help="把技能复制到 <项目>/.agents/skills/")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    root = Path(args.project).expanduser()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    res = embed(root, name=args.name, date=args.date, tag_baseline=args.tag_baseline,
                copy_skill=args.copy_skill)
    if args.quiet:
        print(f"[stewardship_embed] {res['name']}: score={res['score']}/100 ({res['grade']}) "
              f"agents={res.get('agents_action')} created={len(res['created'])}")
    else:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
