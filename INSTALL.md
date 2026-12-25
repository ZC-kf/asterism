# 安装 · INSTALL

`ai-project-stewardship`（Asterism · 星群）是一个 **Agent Skills 开放格式**的技能包
（`SKILL.md` + `scripts/` + `templates/` + `references/`，零第三方依赖）。
一个包适配所有读 `SKILL.md` 的 harness：Codex、Cursor、Gemini CLI、GitHub Copilot / VS Code、OpenCode、goose、Amp、Hermes……以及任何自建 agent。

## 一行安装（四选一）

```bash
# A. 本仓库脚本（推荐：装到本机所有 harness + 写全局默认规则 + Hermes auto_load）
curl -fsSL https://raw.githubusercontent.com/ZC-kf/asterism/main/install.sh | bash
#    Windows PowerShell：
irm https://raw.githubusercontent.com/ZC-kf/asterism/main/install.ps1 | iex
#    已经 clone 了：
./install.sh            # 或 .\install.ps1

# B. skills.sh CLI（Node ≥ 22.20）
npx skills add ZC-kf/asterism --skill ai-project-stewardship -g -y

# C. GitHub CLI（≥ 2.106，preview）
gh skill install ZC-kf/asterism ai-project-stewardship --agent universal --scope user
```

**装到当前项目**（随项目加载 + 生成维护文档）：

```bash
./install.sh --project          # = 复制到 ./.agents/skills/ + 跑 stewardship_embed.py
# 或：
python <skill>/scripts/stewardship_embed.py . --copy-skill
```

**没列出的 harness**（自建 agent、其它读 `SKILL.md` 的工具）：把它的技能目录和全局指令文件告诉安装器即可：

```bash
./install.sh --dir <该 harness 的技能目录> --rule-file <该 harness 的全局指令文件>
# PowerShell：.\install.ps1 -Dir <...> -RuleFile <...>
```

## install.sh 做了什么

1. **技能本体** → `~/.agents/skills/ai-project-stewardship/`
   （共享目录：Codex、Cursor、Gemini CLI、OpenCode、Copilot、goose、Amp 等都会读）
2. **各 harness 用户级目录**（存在才装）：`~/.codex/skills/`、`~/.cursor/skills/`、`~/.gemini/skills/`、`~/.config/opencode/skills/`、`~/.copilot/skills/`、`~/.hermes/skills/software-development/`；其它目录用 `--dir`
3. **全局默认规则段**（带 `<!-- ai-project-stewardship:global-start -->` 标记，幂等、可删）：
   `~/.codex/AGENTS.md`、`~/.gemini/GEMINI.md`、`~/.config/opencode/AGENTS.md`、`~/.cursor/rules/ai-project-stewardship.mdc`；其它文件用 `--rule-file`
   → 让每个 harness 在**所有会话**里都把 `ai-project-stewardship` 当默认长任务技能：开工先读 `SKILL.md`；有 `docs/stewardship/STATUS-CARD.md` 先读现状卡
4. **Hermes**：`hermes config set skills.auto_load [...]` 自动追加 `ai-project-stewardship`（每个新会话全量加载）

选项：`--project` ｜ `--only agents,codex,cursor,gemini,opencode,copilot,hermes` ｜ `--dir <path>` ｜ `--rule-file <path>` ｜ `--no-rule` ｜ `--dry-run` ｜ `--uninstall`（PowerShell 版：`-Project` `-Only` `-Dir` `-RuleFile` `-NoRule` `-DryRun` `-Uninstall`）

## 各 harness 从哪找技能（2026 核查）

| Harness | 用户级技能目录 | 项目级技能目录 | 全局指令文件（默认规则写在这） |
|---|---|---|---|
| **Codex**（CLI / IDE / app） | `~/.agents/skills/`（兼容 `~/.codex/skills/`） | `.agents/skills/`（从 cwd 向上扫到 repo 根） | `~/.codex/AGENTS.md` |
| **Cursor** | `~/.agents/skills/`、`~/.cursor/skills/` | `.agents/skills/`、`.cursor/skills/` | `~/.cursor/rules/*.mdc` |
| **Gemini CLI** | `~/.gemini/skills/` 或 `~/.agents/skills/` | `.gemini/skills/` 或 `.agents/skills/` | `~/.gemini/GEMINI.md` |
| **GitHub Copilot / VS Code** | `~/.copilot/skills/`、`~/.agents/skills/` | `.github/skills/`、`.agents/skills/` | — |
| **OpenCode** | `~/.config/opencode/skills/`、`~/.agents/skills/` | `.agents/skills/` | `~/.config/opencode/AGENTS.md` |
| **goose / Amp** | `~/.agents/skills/` | `.agents/skills/` | — |
| **Hermes** | `$HERMES_HOME/skills/<分类>/` + `skills.auto_load` | `.hermes/skills/` 或 `.agents/skills/`（需 `hermes skills trust <repo>`） | `config.yaml` 的 `skills.auto_load`（官方机制） |
| **其它 Agent Skills harness** | 多数读 `~/.agents/skills/`（其余用 `--dir`） | 多数读 `.agents/skills/` | 用 `--rule-file` |

> 依据：Agent Skills 开放标准（<https://agentskills.io>）+ 各家官方文档（2026-08 核查）。
> 项目里的 `.agents/skills/` 是跨 harness 事实标准目录（Codex、Cursor、Gemini CLI、OpenCode、Copilot、goose、Amp、Hermes 都认）。

## Hermes 细节

- **默认加载（全局长任务使用）**：`skills.auto_load` 列表（`install.sh` 会自动加）

  ```bash
  hermes config set skills.auto_load '["ai-project-stewardship"]'
  hermes config get skills.auto_load
  ```

  效果：每个新会话（CLI / TUI / Desktop / 网关 / cron）把技能作为 fully loaded skill blocks 注入。

- **项目级**：`hermes skills trust <repo>` → 在仓库里开会话时加载 `<repo>/.hermes/skills` 或 `<repo>/.agents/skills` 下的同名技能。
- 会话内加载：`skill_view(name="ai-project-stewardship")`。
- 注意：`hermes skills install <raw-url>` 只抓单个 `SKILL.md`，**不会**带上 `scripts/`、`templates/`、`references/` — 请用上面的一行安装。

## 项目级：让每个项目自动用

```bash
python skills/ai-project-stewardship/scripts/stewardship_embed.py <项目> --copy-skill
# 或 ./install.sh --project（在项目目录里执行）
```

产出（幂等）：

```
<项目>/docs/stewardship/report-<date>.md|json   # 体检报告（0–100 + P0/P1/P2）
<项目>/docs/stewardship/STATUS-CARD.md          # 现状卡（缺才建）
<项目>/docs/stewardship/VISION.md               # 北极星：原则 + 禁区（缺才建）
<项目>/docs/stewardship/ACCEPTANCE.md           # 验收清单（缺才建）
<项目>/AGENTS.md（或已有 .hermes.md）           # 维护段（marker 包裹）
<项目>/.agents/skills/ai-project-stewardship/   # 项目级技能副本（--copy-skill）
```

- `--tag-baseline`：git 仓库 + 工作区干净 + 无基线 tag 时，打 `stewardship-baseline-YYYYMMDD`。
- 项目内出现 `docs/stewardship/STATUS-CARD.md` 或 AGENTS 维护段后，任何 harness 的 agent 都会「按项目自动」走该技能（规则段 + 技能 description 双保险）。

## 「默认全局长任务使用」是怎么生效的

| 层 | 机制 |
|---|---|
| 自动发现 | harness 启动时扫技能目录，按 `description` 判断何时加载（所有 Agent Skills harness 共通） |
| 全局规则 | `install.sh` 写的规则段：所有会话、任何任务，开发/清理/长任务开工前先读 `SKILL.md` |
| Hermes 特化 | `skills.auto_load` → 每个新会话全量注入技能正文 |
| 项目级 | `docs/stewardship/STATUS-CARD.md` + `VISION.md` + `AGENTS.md` 维护段 |
| 按项目自适应 | 技能内 Adopt 模式：进项目先 `stewardship_scan.py` 体检 → 按 P0/P1/P2 对症处理 |

## 卸载 / 更新

```bash
./install.sh --uninstall        # 删全局技能副本 + 规则段（项目里的 docs/stewardship 与 AGENTS 维护段保留，自决）
# 更新：重跑一行安装即可（或 npx skills update / gh skill 更新）
```

Hermes：`hermes config set skills.auto_load '[]'` 或从列表中移除 `ai-project-stewardship`。

## 手动安装（离线 / 其它 harness）

```bash
git clone https://github.com/ZC-kf/asterism.git
mkdir -p ~/.agents/skills
cp -R asterism/skills/ai-project-stewardship ~/.agents/skills/
```

其它 harness：把整个 `skills/ai-project-stewardship/` 拷进它的技能目录（或 `./install.sh --dir <dir>`），
全局默认规则写进它的指令文件（或 `--rule-file <file>`）；任何能读文件的 agent 框架，在项目 `AGENTS.md` 里引用其 `SKILL.md` 也可以。
