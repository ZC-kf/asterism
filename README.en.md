# ASTERISM · 星群

> **The model is disposable. The constellation is not.**
> **模型是一次性的。星群不是。**

---

## PREFACE · 序

Every new session arrives like a fresh hand: fast, fluent, no memory of yesterday, no stake in tomorrow.
Left alone, it turns one bug into three hundred lines, builds a monument to dead code, and feeds your project until the project resembles its own ruins.

We don't trust conscience. We trust institutions.
Baselines are nails. Briefs are blades. Acceptance is a blood test. Subtraction rounds are the furnace.
Every commit must draw blood — **net lines deleted, or proof that nothing was wasted**.

Asterism doesn't train models or sell you a framework. It does one thing:
takes "the long term" out of the model's head and welds it into the project.

**AI is a disposable worker. Your project must not be the burial good.**

> 每开一个新会话，都是新来的工人：手快、嘴甜、不记得昨天，也不对明天负责。
> 它会把一行 bug 修成三百行，会给死代码立碑，会把你的项目越养越大，直到它看起来像自己的废墟。
>
> 我们不信自觉。我们只信制度。基线是钉子，工单是刀，验收是血检，减法轮是焚化炉。
> 每一次提交都要见血——要么净删行数，要么证明没白改。
>
> 星群不训练模型，也不发明新框架。它只做一件事：把「长期」从模型的记忆里抽出来，焊进项目里。

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-all%20harnesses-6b4fbb.svg)](INSTALL.md)
[![Version](https://img.shields.io/badge/version-2.2.0-blue.svg)](CHANGELOG.md)

---

## The name · 名字

**Asterism** — in astronomy, a group of stars smaller than a constellation: many separate fires that happen to hold a shape.

The stars are models: disposable, many, each burning out on its own.
The asterism is the project: its shape outlives any single star.

The repo is **asterism**; the skill it ships is **ai-project-stewardship** (the name Hermes loads). Same thing:
a set of institutions for keeping long-lived AI-built projects from rotting.

---

## The pain

- **Fresh builds feel great; later iterations make things worse.** Nothing froze the good state; verification is vibes; there is no way back.
- **Optimization pours concrete.** Models default to *adding* (patches, comments, fallbacks, parallel branches) and never *subtracting*. The same spot gets patched a third time.
- **Comments become landfill** and burn tokens every turn; stale comments contradict the code.
- **The next model can't read the project.** Facts live in chat logs, dead comments and three contradictory docs.
- **You fall from manager back to operator** — micromanaging lines instead of owning the "what" and "what counts as done".
- **Rules don't bind models.** "very important" / "critical" backfires with over-obedient new models.

**Root cause:** models are day laborers — no memory of yesterday, no stake in tomorrow, no accountability.
Longevity has to be externalized into a system:

| Pain | Remedy baked into this skill |
|---|---|
| Lost good state | **Baseline**: git tag + 5–10 runnable acceptance checks + rollback |
| Next model can't read it | **Status card**: a one-screen single source of truth |
| Drift & micromanagement | **Round brief**: what / why / forbidden / done |
| Self-review | **Independent acceptance**: reviewer ≠ author; runnable evidence |
| Add-only growth | **Budgets + subtraction rounds**: net-negative lines; comments only say why |
| Patch-on-patch | **Two strikes → revert + whole-file rewrite** |
| Rules as prose | **Hard gates**: AGENTS.md + hooks / lint / tests / permissions; recipes in `references/gates.md` |
| Roaming boundaries | **North star**: `VISION.md` — principles + forbidden zones, checked item by item in review |
| Giant files & collisions | **Hard line cap + churn hotspot files** (scan: the code file changed most in the last 60 commits) |
| Creeping cost | **Median cost curve** (7-day sliding window): a sudden jump means the code just got messy |
| Trusting AI-written unit tests | **E2E is the acceptance floor**; AI editing a test to make it pass = rejected |
| Bloated context | Fresh sessions read only the status card + relevant files |

**v2.2 additions:** north-star `VISION.md` (principles + forbidden zones + temptation tests), lint / hard line-cap / hotspot / CI-batching recipes in `references/gates.md`, median cost curve, E2E as the acceptance floor, a monthly retrospective round (rules may only shrink), and scanner checks for lint config, E2E and churn hotspots.

## Adopt mode (for projects already rotting)

```bash
python skills/ai-project-stewardship/scripts/stewardship_scan.py . \
  --md docs/stewardship/report-$(date +%F).md
# or one-shot embed: report + status card + north star + acceptance + AGENTS section (idempotent)
python skills/ai-project-stewardship/scripts/stewardship_embed.py . --copy-skill
```

Six steps: **scan → read the score → stop the bleeding (P0) → install the system → clear mines (P1) → move to a steady rhythm**.
No business-code changes in the first Adopt round. The score is a dashboard, not a goal.

## Install

**One line — every harness + global default rule + Hermes auto_load:**

```bash
# macOS / Linux / Git Bash / WSL
curl -fsSL https://raw.githubusercontent.com/ZC-kf/asterism/main/install.sh | bash
# Windows PowerShell
irm https://raw.githubusercontent.com/ZC-kf/asterism/main/install.ps1 | iex
# or with Node ≥ 22.20 / gh ≥ 2.106:
npx skills add ZC-kf/asterism --skill ai-project-stewardship -g -y
gh skill install ZC-kf/asterism ai-project-stewardship --agent universal --scope user
```

Installs into `~/.agents/skills/` (shared by Codex, Cursor, Gemini CLI, OpenCode, Copilot, goose, Amp),
`~/.codex/skills/`, `~/.cursor/skills/`, `~/.gemini/skills/`, `~/.config/opencode/skills/`,
`~/.copilot/skills/` and Hermes `~/.hermes/skills/…`; writes a marked "default long-task skill" rule block into
each harness's global instruction file (`~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`,
`~/.config/opencode/AGENTS.md`, `~/.cursor/rules/ai-project-stewardship.mdc`).
Any harness we did not list: `--dir <skill-dir> [--rule-file <global-instructions-file>]`.

**Hermes default load** (install.sh does it for you):

```bash
hermes config set skills.auto_load '["ai-project-stewardship"]'
```

**Project-local**: `./install.sh --project`, or

```bash
python skills/ai-project-stewardship/scripts/stewardship_embed.py . --copy-skill
```

Full harness matrix, `--only` / `--no-rule` / `--uninstall`, manual install: [INSTALL.md](INSTALL.md).

## License

MIT
