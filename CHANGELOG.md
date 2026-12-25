# Changelog

All notable changes to **ai-project-stewardship** are documented here.
The format loosely follows [Keep a Changelog](https://keepachangelog.com/); versions follow semver.

## [2.2.1] — 2026-12-25

**补齐产出清单 + 发布整包**

- `AGENTS.md` / `INSTALL.md` 的幂等产出清单补上 `docs/stewardship/VISION.md`（项目级生效表同步）。
- 发布附件首次提供**完整技能包**下载：`ai-project-stewardship-2.2.1.zip`（整个 `skills/ai-project-stewardship/` 目录：SKILL.md + scripts + templates + references，解压即用）。
- 版本号同步：SKILL.md / 两个脚本 / README badge / llms.txt。

## [2.2.0] — 2026-12-25

**北极星 · 门禁配方 · 成本体检 · E2E 底线**

- 新增 `templates/vision.md`（北极星：原则 + 禁区 + 诱惑测试，每条指一次真实提交）；`stewardship_embed.py` 会自动建 `docs/stewardship/VISION.md` 骨架，并在 AGENTS.md 维护段里引用。
- `stewardship_scan.py` v2.2.0：
  - 文档维度改为 现状卡 +8 / 北极星 +4 / AGENTS +5 / README +3；
  - 验证维度改为 测试数 +12 / 覆盖率比 +4 / **lint 配置 +4**；
  - 防膨胀加入 **冲突热点文件**（近 60 次提交内单代码文件被改 ≥ 50% 扣 3 分）；
  - 新增发现：`no-vision`(P1)、`no-lint-gate`(P2)、`no-e2e`(P2)、`hot-file`(P2)；
  - 报告新增「改动热点」表 + 「成本与效率体检」三条提示词；JSON 新增 `docs.vision` / `gates.lint` / `tests.e2e*` / `git.hot_*`。
- 新增 `references/gates.md`：lint / 单文件行数硬上限（eslint / pylint / pre-commit 片段）/ 冲突热点 / CI 批处理 / 平台宕机叫停 / 成本中位曲线 / 会话复盘（只减不增、人点头）/ E2E 底线。
- 铁律 8 → 13 条：补 Adopt 先体检不动刀、分数是仪表、**北极星优先于直觉**、**少信 AI 自写的单测**、**成本也是仪表**。
- `templates/acceptance.md` 加 E2E 与「测试可信」两条；`templates/house-rules.md` 扩到 13 条（门禁 / 北极星 / 成本 / 平台宕机叫停）。
- `SKILL.md`：Step 2 改为「现状卡 + 北极星」；Step 7 节律加**复盘轮**与成本体检；新增「硬门禁」段；Red Flags / Pitfalls / Verification / 工具表同步。
- `install.sh` / `install.ps1` 的全局规则段补北极星与两条新铁律；README 中英双语补 v2.2 表格行与十三条铁律速览；llms.txt 加 gates.md 与新模板。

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
