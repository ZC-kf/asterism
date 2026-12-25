# AGENTS.md — Asterism 星群 / ai-project-stewardship

你是 AI agent。如果人类让你「安装这个技能」「把这个技能装到本机 / 这个项目」，按下面做。

## 是什么

- 技能名：`ai-project-stewardship`，位于本仓库 `skills/ai-project-stewardship/`（SKILL.md + scripts + templates + references，零依赖）
- 用途：AI 参与长期项目时的维护制度 —— 基线、工单、独立验收、减法轮；治「越优化越差 / 越改越乱 / 屎山化」
- 兼容：Agent Skills 开放格式；Codex、Cursor、Gemini CLI、GitHub Copilot / VS Code、OpenCode、goose、Amp、Hermes 及任何能读 SKILL.md 的 harness

## 30 秒安装（挑一条你能跑的）

1. 有 `gh`（≥ 2.106）：
   `gh skill install ZC-kf/asterism ai-project-stewardship --agent universal --scope user`
2. 有 Node ≥ 22.20：
   `npx skills add ZC-kf/asterism --skill ai-project-stewardship -g -y`
3. 有 bash + curl（macOS / Linux / Git Bash / WSL）：
   `curl -fsSL https://raw.githubusercontent.com/ZC-kf/asterism/main/install.sh | bash`
4. 有 PowerShell（Windows）：
   `irm https://raw.githubusercontent.com/ZC-kf/asterism/main/install.ps1 | iex`
5. 已经在本仓库里：`./install.sh`（或 `.\install.ps1`）

`install.sh` 默认做全套：`~/.agents/skills/` + 各 harness 用户目录 + 全局默认规则段 + Hermes `skills.auto_load`。
没列到的 harness 用 `--dir <技能目录>` / `--rule-file <全局指令文件>`（PowerShell：`-Dir` / `-RuleFile`）接入。

## 装到当前项目（随项目加载）

```bash
python skills/ai-project-stewardship/scripts/stewardship_embed.py . --copy-skill
# 或（在项目根目录）：
./install.sh --project
```

幂等产出：`docs/stewardship/{report-<date>.md|json, STATUS-CARD.md, VISION.md, ACCEPTANCE.md}`、
`AGENTS.md` 维护段（`<!-- ai-project-stewardship:start -->` 包裹）、`.agents/skills/ai-project-stewardship/`。

## 装完验证

- 技能目录存在：`~/.agents/skills/ai-project-stewardship/SKILL.md`（以及 `~/.codex/skills/...`、`~/.cursor/skills/...` 等）
- 规则段存在：`grep -l "ai-project-stewardship:global-start" ~/.codex/AGENTS.md ~/.gemini/GEMINI.md ~/.config/opencode/AGENTS.md ~/.cursor/rules/ai-project-stewardship.mdc`
- Hermes：`hermes config get skills.auto_load` 含 `ai-project-stewardship`

## 边界

- 不改业务代码：本仓库只有技能文档 + 两个 Python 标准库脚本
- `stewardship_scan.py` 只读；`stewardship_embed.py` 幂等写 `docs/stewardship/` 与 `AGENTS.md` 维护段
- 不联网、不存密钥；脚本不读 >2MB 文件、不扫 `.venv` / `node_modules`
