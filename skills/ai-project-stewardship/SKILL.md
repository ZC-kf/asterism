---
name: ai-project-stewardship
description: "Use when 项目长期开发或长任务越改越乱：基线+制度+交接+减法轮。"
version: 2.1.1
author: 辰辰, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [project-maintenance, long-horizon, anti-slop, stewardship, ai-coding, 长期维护]
    homepage: https://github.com/ZC-kf/asterism
    related_skills: [spec-driven-development, code-review-and-quality, simplify-code, context-engineering]
---

# AI 项目长期维护（AI Project Stewardship）

跨多轮、跨会话地用 AI 维护同一个项目时，防「越优化越差、越改越乱、屎山化」的制度层。
核心心法：**你是业主（manager），模型是一次性工人**——记不住昨天、不心疼以后、不负责兜底。
所以长期性必须外置成制度：**记忆外置、标准外置、门禁外置、删除外置**。
本技能只管「长期不腐化」；需求分析用 `spec-driven-development`，质量审查用 `code-review-and-quality`，清理用 `simplify-code`。

**装载（任意 harness）**：纯文件技能，无第三方依赖。harness 自动发现就直接用；
否则把整个 `skills/ai-project-stewardship/` 放进 `~/.agents/skills/` 或项目 `.agents/skills/`；
也可以直接读本文件照做。一行安装：`curl -fsSL https://raw.githubusercontent.com/ZC-kf/asterism/main/install.sh | bash`
（或 `npx skills add ZC-kf/asterism --skill ai-project-stewardship -g -y`）。

## When to Use

- 同一项目/模块要跨多轮、多会话被 AI 改（≥3 轮或跨天）
- 出现「刚建好挺好、越优化越差」「越改越乱」「帮我理一理」「成屎山了」
- **中途接手**一个已经在腐烂的项目 → 走 Adopt 模式（先体检不动刀）
- 任何「优化 / 重构 / 清理」开工之前
- 长任务要中途交接、换会话、换模型续跑
- Don't use for: 一次性脚本、单轮问答、纯文档任务；从零做新功能配 `spec-driven-development`

## 两种模式

| 模式 | 什么时候 | 入口 |
|---|---|---|
| **Steward（常规轮次）** | 新项目 / 已有基线与制度 | 8 条铁律 + Procedure（下） |
| **Adopt（中途接管）** | 项目已在烂 / 半路加入 | 扫描体检 → 判读 → 止血 → 建制度（下） |

### Adopt：中途接管（先体检、后动刀）

1. **扫描**：`python scripts/stewardship_scan.py <项目> --md docs/stewardship/report-<date>.md --json docs/stewardship/report-<date>.json`
   → 0–100 分 + P0/P1/P2 痛点清单。**完成判据**：报告落盘、能说出 1–3 个 P0。
2. **判读**：≥85 A 健康（转常规）；70–84 B 良好；50–69 C 待整理；<50 D 要止血。
3. **止血（P0）**：无 git → init / 复制备份；无基线 tag → `git tag good-v1`；脏工作区 → 先提交或 stash；无测试 → 先写 5–10 条冒烟验收；同处叠 3 层补丁 → 回滚 + 整块重写。**止血轮不加功能。**
4. **建制度**：现状卡 → `docs/stewardship/STATUS-CARD.md`（`templates/status-card.md`，≤1 屏）；验收清单 `templates/acceptance.md`；`templates/house-rules.md` 贴进 AGENTS.md。
5. **排雷（P1）**：从报告挑 1–2 个，每项一张工单（预算 + done）：拆大文件 / 删注释代码 / 去重。一轮一件事。
6. **转制度（P2）**：每轮工单 + 验收 + 交接四行；每 2 周减法轮；30 天后复扫对比分数。

一键嵌入（体检报告 + 现状卡骨架 + 验收骨架 + AGENTS 维护段，幂等）：
`python scripts/stewardship_embed.py <项目> [--copy-skill] [--tag-baseline]`
细则：`references/adopt-playbook.md`。

## 真痛点（诊断）

训练奖励的是「这一轮做对」，不是「三年后好维护」——模型默认**加**（补丁 / 注释 / 兜底 / 平行分支），不会**删**。

| 症状 | 病根 | 药方 |
|---|---|---|
| 刚建好很好，越改越差 | 好状态没冻结、验收靠感觉 | 基线：tag + 验收清单 + 回滚 |
| 越改越乱、屎山 | 只加不删、注释成灾、同处叠补丁 | 预算 + 减法轮 + 注释只写 why + 两次不过就整块重写 |
| 下一任模型读不懂 | 事实散在聊天 / 过期注释 / 多份文档 | 单一事实来源：≤1 屏现状卡 + 交接四行 |
| 你变成逐句遥控 | 优化期从 manager 掉回 operator | 每轮重新写工单（what / why / 禁区 / done） |
| 规矩管不住模型 | 形容词提醒而非硬约束 | AGENTS.md + hooks / lint / 测试 / 权限 |
| 上下文又贵又蠢 | 旧对话 / 死代码 / 注释每轮重读 | 新会话只读现状卡 + 相关文件；过期即删 |

## 铁律

1. **没有基线不开工**：没有回滚点的「优化」不做。
2. **每轮一张工单**：what / why / 禁区 / done（含「原来能用的必须还能用」）。口头「再改改」不算。
3. **一轮一件事，一轮一 commit**：不顺手重构，不「整体优化一气呵成」。
4. **验收者 ≠ 作者**：换干净会话 / 子 Agent 审；证据可跑（测试 / 截图 / 回读），不信「做好了」。
5. **只加不删 = 欠债**：清理轮 KPI 是净删行数；注释只写 why，禁版本注释和注释掉的死代码。
6. **同一处修两次还不对 → 回滚 + 整块重写**，不叠第三层补丁。
7. **模型读什么由你给**：新会话只喂现状卡 + 相关文件，不拖旧对话。
8. **规矩进工具**：lint / hook / 测试 / 权限，不靠形容词（「very important / critical」反而让模型做过头）。
9. **Adopt 先体检不动刀**：中途接手的止血轮禁止改业务代码，只准扫描 / 备份 / 补验收。
10. **分数是仪表不是目标**：别为刷分删测试；以证据为准。

## Procedure（Steward 常规轮次）

### Step 0 — 盘点（2 分钟）

`search_files` 看目录树，`terminal` 看 git 状态；数最大文件、TODO / 注释残留、重复逻辑。
**完成判据**：知道有没有基线 tag、有没有现状卡、最大文件与坏味道在哪。

### Step 1 — 立基线（没有就建，一次性）

- git 仓库：`git status` 干净后给可用状态打 tag（如 `good-v1`）；无 git 的复制一份目录或 zip。
- 写一份**可跑验收清单**（5–10 条，`templates/acceptance.md`）：怎么启动、关键流程、期望现象；能脚本化 / 截图的最好。
- **完成判据**：tag 存在 + 清单逐条能跑 + 结果记录在案。

### Step 2 — 写现状卡（≤1 屏，约 30 行）

按 `templates/status-card.md`：目标 / 怎么跑 / 结构（≤10 行） / 不能碰 / 已知坑 / 交接。
已有就对照现实校对一遍，不轻信过期文档。
**完成判据**：六段齐全、每段一两行、每条指着真实路径。

### Step 3 — 写工单（每轮一份）

按 `templates/round-brief.md`，五栏必填：what（这轮交付什么）/ why（解决什么问题）/ 禁区（不碰的文件、接口、依赖）/ done（可测 + 不退化声明）/ 预算（默认净增 ≤ 50 行、新文件 ≤ 1、新依赖 0）。
**完成判据**：五栏无空项；done 里有可跑证据；禁区指名道姓。

### Step 4 — 派工施工

把 **现状卡 + 相关文件 + 工单 + `templates/house-rules.md`** 交给一个干净会话或子 Agent（`delegate_task`）。
禁：顺手重构、无审批新依赖、what 型注释、超预算改动；违者打回。
**完成判据**：回执含改动文件、净增行、新增注释、验证方式；diff 只覆盖工单范围。

### Step 5 — 独立验收 + 裁决

换一个干净会话 / 子 Agent 或自己跑：对照基线跑验收清单、读 diff、查越界。
- **通过** → commit；里程碑可打新 tag。
- **不过** → 回滚到上一个好 tag。
- **同一处第二次仍不过** → 停手，把需求写成干净 spec，整文件 / 整模块重写（一次生成）。
**完成判据**：三选一裁决明确（过 / 回滚 / 重写），附验收输出证据。

### Step 6 — 交接（四行）

写入现状卡或 `STATE.md` 的交接段：改了什么 / 怎么验证 / 没做什么 / 为什么这样选。
**只留当前有效版本，过期的删掉**——状态文档不是流水账。
**完成判据**：四行齐全；现状卡已同步；下轮新人只读它就能开工。

### Step 7 — 节律（按时钟，不是每轮）

- **减法轮**（每 2 周或每 5–8 轮）：只删不加，行为不变（验收过）+ 行数下降。删死代码、合并重复、删过期注释、刷新现状卡。
- **半年大扫**：清掉过时的规则 / skills / hooks 裸跑一轮，看新模型还缺什么，只补真的需要的。
- **never-get-to list**（可选）：每周从「一直想做没做」里挑一条，做成 skill 或定时任务。
**完成判据**：有减法的 diff 和行数对账；没有「只会加」的轮次。

## Red Flags（任一条命中就停手）

- 最近一轮没有回滚点 / 没有 done 证据
- 同一文件同一处第 3 次「再修一下」
- 注释里出现日期、「修复」字样、被注释掉的整段代码
- 单文件 > 300 行；同一逻辑两份
- 现状卡一周没更新，或与实际对不上
- 净增行连续 3 轮为正且无删减
- 扫描 D（<50）却连续 3 轮加功能

## Pitfalls

- **没有测试就大删** → 先补 5–10 条冒烟验收，再开减法轮。
- **把 brief 写成操作手册** → 只给 what / why / 边界 / done，how 留给模型；写死步骤会锁死解法。
- **写小作文式 guardrail** → 用「别碰 X 目录」这种可执行句子；强调词会适得其反。
- **现状卡写成大百科** → 超一屏就没人读；细节放代码旁边或 references。
- **自己审自己** → 作者会话审自己写的代码≈没审；换干净会话。
- **优化轮和清理轮混在一起** → 混了两件都做不好；分开。
- **关键决定只留在聊天里** → 必须落到文件（现状卡 / 交接）。
- **信分数不信证据** → 扫描是启发式；先读 finding 的 evidence 再决定。

## Verification

- [ ] 有 `good-*` / `stewardship-baseline*` tag，且回滚走过一次
- [ ] 每轮有工单 + 验收输出 + 交接四行
- [ ] 清理轮净删行数 > 0；最大文件 ≤ 300 行（或已登记例外）
- [ ] 新会话只靠现状卡能否 5 分钟内开工
- [ ] 复扫分数不比上次低（或已解释原因）
- [ ] `search_files` 抽查注释：搜不到日期 / 版本字样

## 工具与模板

| 文件 | 用途 |
|---|---|
| `scripts/stewardship_scan.py` | 体检扫描：0–100 分 + P0/P1/P2 发现，MD / JSON 输出（Python 3.8+ 标准库） |
| `scripts/stewardship_embed.py` | 一键嵌入：体检报告 + 现状卡 + 验收骨架 + AGENTS 维护段（`--copy-skill` / `--tag-baseline`） |
| `templates/status-card.md` | 一页现状卡 |
| `templates/round-brief.md` | 轮次工单 + 收工回执 |
| `templates/acceptance.md` | 验收清单 |
| `templates/house-rules.md` | 可贴进 AGENTS.md 的 house rules |
| `references/adopt-playbook.md` | Adopt 中途接管细则 |
| `references/scan-metrics.md` | 扫描指标与评分口径 |
