# 星群 · ASTERISM

> **模型是一次性的。星群不是。**
> **The model is disposable. The constellation is not.**

---

## 序 / PREFACE

每开一个新会话，都是新来的工人：手快、嘴甜、不记得昨天，也不对明天负责。
它会把一行 bug 修成三百行，会给死代码立碑，会把你的项目越养越大，直到它看起来像自己的废墟。

我们不信自觉。我们只信制度。
基线是钉子，工单是刀，验收是血检，减法轮是焚化炉。
每一次提交都要见血——**要么净删行数，要么证明没白改**。

星群不训练模型，也不发明新框架。它只做一件事：
把「长期」从模型的记忆里抽出来，焊进项目里。

**AI 是一次性工人。项目不能是殉葬品。**

> Every new session arrives like a fresh hand: fast, fluent, no memory of yesterday, no stake in tomorrow.
> Left alone, it turns one bug into three hundred lines, builds a monument to dead code, and feeds your project until the project resembles its own ruins.
>
> We don't trust conscience. We trust institutions.
> Baselines are nails. Briefs are blades. Acceptance is a blood test. Subtraction rounds are the furnace.
> Every commit must draw blood — net lines deleted, or proof that nothing was wasted.
>
> Asterism doesn't train models or sell you a framework. It does one thing:
> takes "the long term" out of the model's head and welds it into the project.
>
> **AI is a disposable worker. Your project must not be the burial good.**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-all%20harnesses-6b4fbb.svg)](INSTALL.md)
[![Version](https://img.shields.io/badge/version-2.2.1-blue.svg)](CHANGELOG.md)

---

## 名字 / THE NAME

**Asterism（星群）**：天文学里，比星座小的一群星——许多颗各自燃烧的星，刚好排成一个形状。

星是模型：一次性的、很多颗、各自发光也各自熄灭。
星群是项目：形状不随哪一颗熄灭而消失。

仓库叫 `asterism`；它装的技能叫 `ai-project-stewardship`（Hermes 里按这个名字加载）——同一件东西：一套让长期 AI 项目不腐烂的制度。

---

## 这份技能解决的痛点（重点）

用 AI 写代码，**第一版常常惊艳**。但项目只要活过几轮迭代，就开始变味：

| 你看到的症状 | 实际发生了什么 |
|---|---|
| **刚建好最好，越优化越差** | 好版本没被冻结成基线，改坏了看不出来，也回不去。验收全靠「感觉好了」。 |
| **越改越乱，代码堆成山** | 模型默认做**加法**：打补丁、加注释、加兜底、开平行分支。没有人做减法。同一处改了三次还在改。 |
| **注释成灾，Token 白烧** | 注释写满「这是什么」、修改历史、被注释掉的旧代码。下一轮模型把这些全读一遍，又贵又容易被过期注释带偏。 |
| **下一任模型读不懂** | 项目事实散在聊天记录、过期注释、三五份互相矛盾的文档里。换个会话、换个模型就要重新考古。 |
| **你自己从 manager 掉回 operator** | 本来该定方向、定验收，结果变成逐句遥控「这句再改改」「这个颜色深一点」。 |
| **规矩管不住模型** | 靠 `very important` / `千万别` 这种强调词提醒——新模型太听话，反而做过头。 |

### 根因：模型是一次性工人，而项目里没有制度

模型训练奖励的是「**这一轮做对**」，不是「三年后好维护」。它：

- **记不住昨天** —— 上下文一换就归零；
- **不心疼以后** —— 不会为技术债、复杂度、可维护性负责；
- **不负责兜底** —— 说「做好了」只是礼貌。

所以它的默认行为永远是**加**，不是**删**；长期性不可能靠模型自觉，只能**外置成制度**。

> 一句话：**你在当 manager，但你的公司没有制度、没有档案、没有质检、没有保洁。**

---

## 解法：四个外置 + 十三条铁律

> **记忆外置、标准外置、门禁外置、删除外置。**

| 痛点 | 药方（技能里的机制） |
|---|---|
| 好版本丢了、改坏看不见 | **基线**：git tag + 5–10 条可跑验收清单 + 随时回滚 |
| 下一任模型读不懂 | **现状卡**：≤1 屏单一事实来源（目标 / 怎么跑 / 结构 / 禁区 / 已知坑） |
| 逐句遥控、目标漂移 | **工单**：每轮 `what / why / 禁区 / done`（含「原来能用的还能用」） |
| 自己审自己 | **独立验收**：验收者 ≠ 作者；证据可跑（测试 / 截图 / 回读） |
| 只加不删、注释成灾 | **预算 + 减法轮**：净增行预算、注释只写 why、每 2 周一次只删不加 |
| 同一处反复打补丁 | **两次不过 → 回滚 + 整块重写**（干净 spec 一次生成） |
| 规矩靠嘴说 | **硬门禁**：AGENTS.md + hooks / lint / 测试 / 权限；配方见 `references/gates.md` |
| 边界拍脑袋、越改越偏 | **北极星**：`VISION.md` 原则 + 禁区，审查时逐条对照 |
| 大文件与撞车 | **行数硬上限 + 冲突热点文件**（扫描器算近 60 次提交被改最多的代码文件） |
| 成本悄悄抬升 | **中位成本曲线**（7 天滑窗）：哪周抬头，回头查那周改了什么 |
| 信了 AI 自写的单测 | **E2E 为验收底线**；发现 AI 改测试让它通过 = 打回 |
| 上下文越积越乱 | 新会话只喂现状卡 + 相关文件；**过期即删** |

### 十三条铁律（速览）

1. **没有基线不开工** —— 没有回滚点的「优化」不做
2. **每轮一张工单** —— what / why / 禁区 / done
3. **一轮一件事，一轮一 commit** —— 不顺手重构
4. **验收者 ≠ 作者** —— 换干净会话 / 子 Agent（最好换家模型）审
5. **只加不删 = 欠债** —— 清理轮 KPI 是净删行数；注释只写 why
6. **同一处两次不过 → 回滚 + 整块重写**
7. **模型读什么由你给** —— 只喂现状卡 + 相关文件，不拖旧对话
8. **规矩进工具** —— lint / hook / 测试 / 权限，不靠形容词
9. **Adopt 先体检不动刀** —— 止血轮禁止改业务代码
10. **分数是仪表不是目标** —— 以证据为准
11. **北极星优先于直觉** —— 边界不清先看 `VISION.md` 的原则 / 禁区，冲突就停手
12. **少信 AI 自写的单测** —— 以 E2E 为验收底线；改测试让它通过 = 打回
13. **成本也是仪表** —— 每任务中位成本突然抬升 = 代码开始变乱的先行信号

---

## 项目已经在烂了？Adopt 中途接管

不是只有新项目能救。跑了很久、已经乱掉的项目，可以**半路接管**——先体检，后动刀：

```bash
# 体检：0–100 分 + P0/P1/P2 痛点清单（只读，不改项目）
python skills/ai-project-stewardship/scripts/stewardship_scan.py . \
  --md docs/stewardship/report-$(date +%F).md

# 或者一键嵌入：体检报告 + 现状卡 + 北极星 + 验收骨架 + AGENTS 维护段（幂等）
python skills/ai-project-stewardship/scripts/stewardship_embed.py . --copy-skill
```

**Adopt 六步**：扫描 → 判读评分 → 止血（P0）→ 建制度 → 排雷（P1）→ 转常规节律。

- 评分五个维度：基线 25 / 文档 20 / 验证 20 / 防膨胀 20 / 注释卫生 15
- **Adopt 第一轮禁止改业务代码**：只准扫描 / 备份 / 补验收
- **分数是仪表不是目标**；分数低 ≠ 项目坏，只说明长期维护制度缺口大
- 发现项带证据与建议，按 P0 → P1 → P2 排优先级

---

## 安装

**一行装完**（所有 harness + 全局默认规则 + Hermes auto_load）：

```bash
# macOS / Linux / Git Bash / WSL
curl -fsSL https://raw.githubusercontent.com/ZC-kf/asterism/main/install.sh | bash
# Windows PowerShell
irm https://raw.githubusercontent.com/ZC-kf/asterism/main/install.ps1 | iex
# 或已有 Node ≥ 22.20 / gh ≥ 2.106：
npx skills add ZC-kf/asterism --skill ai-project-stewardship -g -y
gh skill install ZC-kf/asterism ai-project-stewardship --agent universal --scope user
```

装上什么：`~/.agents/skills/`（Codex / Cursor / Gemini CLI / OpenCode / Copilot / goose / Amp 共用）、`~/.codex/skills/`、`~/.cursor/skills/`、`~/.gemini/skills/`、`~/.config/opencode/skills/`、`~/.copilot/skills/`、Hermes `~/.hermes/skills/…`；并给各 harness 的全局指令文件写「默认长任务技能」规则段（带 marker，可卸）。没列到的 harness：`--dir <技能目录> [--rule-file <全局指令文件>]` 一样接进来。

**设为默认加载（Hermes）**——`install.sh` 会自动做：

```bash
hermes config set skills.auto_load '["ai-project-stewardship"]'
```

**随项目加载**：进项目目录跑 `./install.sh --project`，或

```bash
python skills/ai-project-stewardship/scripts/stewardship_embed.py . --copy-skill
```

全部 harness 对照表、`--only` / `--no-rule` / `--uninstall` 选项、手动安装：见 [INSTALL.md](INSTALL.md)。

---

## 30 秒示例

> **你**：这个项目越改越乱，先给我体检一下。
>
> **AI**：跑 `stewardship_scan` → 47/100（D · 要止血）→ P0：无基线 tag、无测试文件。
> 这轮只止血：先打 `good-v1` tag + 补 5 条冒烟验收，**不加功能**；下轮再挑一个大文件做减法。

---

## 仓库结构

```
skills/ai-project-stewardship/    # 技能本体（整个目录可直接拷贝安装）
├── SKILL.md                      # 主技能：Steward + Adopt 双模式、13 条铁律、Step 0–7
├── scripts/
│   ├── stewardship_scan.py       # 体检扫描：0–100 分 + P0/P1/P2 发现 + 热点 / lint / E2E 检测（MD/JSON）
│   └── stewardship_embed.py      # 一键嵌入项目（幂等）
├── templates/
│   ├── status-card.md            # 一页现状卡
│   ├── vision.md                 # 北极星：原则 + 禁区 + 诱惑测试
│   ├── round-brief.md            # 轮次工单 + 收工回执
│   ├── acceptance.md             # 验收清单（含 E2E 底线）
│   └── house-rules.md            # 可贴进 AGENTS.md 的 house rules
└── references/
    ├── adopt-playbook.md         # 中途接管细则
    ├── gates.md                  # 门禁配方：lint / 行数上限 / 热点 / CI 批处理 + 成本 + 复盘提示词
    └── scan-metrics.md           # 评分口径与已知局限

docs/pain-points.md               # 痛点长文：为什么 AI 项目会越改越差
docs/quickstart.md                # 5 分钟上手
INSTALL.md · CHANGELOG.md · LICENSE (MIT)
install.sh · install.ps1
```

---

## 设计来源

- 与 AI 长期协作的一线踩坑：**修了 20 轮之后回头看，所有坑都指向同一个缺失——制度。**
- 公开的 AI 辅助工程研究 + 一线开发者的「AI slop」吐槽：人负责规划与验收、模型负责执行；专业度比提示词技巧更能决定成败。

## License

[MIT](LICENSE)
