# Changelog

All notable changes to **ai-project-stewardship** are documented here.
The format loosely follows [Keep a Changelog](https://keepachangelog.com/); versions follow semver.

## [2.1.1] — 2026-12-25

**品牌中立清理（brand-neutral）**

- 全仓移除第三方品牌字样与外部研究引用；README「设计来源」改为中性表述。
- 安装器去掉某个 harness 的专属分支；新增 `--dir <技能目录>` / `--rule-file <全局指令文件>`（PowerShell：`-Dir` / `-RuleFile`），未列出的 harness 用通用参数接入。
- `stewardship_scan.py` / `stewardship_embed.py` 的文档候选不再读取 `.md` 别名文件，只认 `AGENTS.md` / `.hermes.md`。

## [2.1.0] — 2026-12-25

**多 harness 适配 / universal installer**

- `install.sh` / `install.ps1` 重写为**通用安装器**：自动装到 `~/.agents/skills/`（Codex / Cursor / Gemini CLI / OpenCode / Copilot / goose / Amp 共用）+ 各 harness 用户级技能目录（`~/.codex/skills`、`~/.cursor/skills`、`~/.gemini/skills`、`~/.config/opencode/skills`、`~/.copilot/skills`、Hermes `~/.hermes/skills`），并写全局默认规则段（`AGENTS.md` / `GEMINI.md` / Cursor `.mdc` 等），Hermes 自动追加 `skills.auto_load`。
- 支持 `--project`（装到 `./.agents/skills/` 并跑 embed）、`--only`、`--no-rule`、`--dry-run`、`--uninstall`。
- 新增 `AGENTS.md`（给 AI agent 的安装指引）、`llms.txt`（LLM 友好索引）；`INSTALL.md` 重写为全 harness 对照表（含 skills.sh `npx skills add`、`gh skill install` 一行命令）。
- `stewardship_embed.py --copy-skill` 改为复制到 `<项目>/.agents/skills/`（通用目录）；AGENTS 维护段改为 harness 无关表述。
- `SKILL.md` 加「装载（任意 harness）」说明；文档 badge 从 Hermes 改为 Agent Skills。

## 仓库改名 — 2026-12-25

- GitHub 仓库 **ZC-kf/ai-project-stewardship → ZC-kf/asterism**（星群 · Asterism）。旧地址 301 重定向；技能名 `ai-project-stewardship` 与安装路径不变。
- README.md / README.en.md 重写为双语序言（星群版）；代码零改动。

## [2.0.0] — 2026-12-25

First public release. (1.0.0 was an internal draft, never published.)

### Added

- **Adopt mode (mid-project takeover)**: scan → score → stop the bleeding (P0) → install the system → clear mines (P1) → hand over to the steady round loop.
- `scripts/stewardship_scan.py` — stdlib-only, cross-platform, read-only project check-up:
  - 0–100 score across 5 dimensions (baseline 25 / docs 20 / verification 20 / anti-bloat 20 / comment hygiene 15)
  - P0 / P1 / P2 findings with evidence and a suggested first move
  - Markdown + JSON output; heuristic metrics (documented limits)
- `scripts/stewardship_embed.py` — idempotent one-shot embedding into a project:
  - writes `docs/stewardship/report-<date>.md|json`, `STATUS-CARD.md`, `ACCEPTANCE.md`
  - appends a marked maintenance section to `AGENTS.md` / `.hermes.md`
  - optional `--copy-skill` (project-tier Hermes skill) and `--tag-baseline` (safe git baseline tag)
- `templates/acceptance.md` — acceptance checklist template.
- `references/adopt-playbook.md` — detailed mid-project takeover playbook + anti-patterns.
- `references/scan-metrics.md` — scoring formulas, finding catalog, known limits.
- `INSTALL.md`, `install.sh`, `install.ps1`, `README.en.md`, `docs/pain-points.md`, `docs/quickstart.md`.
- MIT license.

### Changed

- `SKILL.md` v2.0.0: **Steward + Adopt** dual mode; 10 rules (added "Adopt 先体检不动刀" and "分数是仪表不是目标"); Step 0–7 loop; updated Red Flags, Pitfalls, Verification and tool table.
- Description pinned for `skills.auto_load` usage; added `homepage` metadata.

## [1.0.0] — 2026-12-25 (internal draft)

- Initial skill: baseline / round brief / independent acceptance / handover / subtraction round + status card & house-rules templates.
