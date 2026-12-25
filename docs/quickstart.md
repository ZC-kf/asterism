# 5 分钟上手

## 0）安装

见 [INSTALL.md](../INSTALL.md)。一行（所有 harness + 全局默认规则）：

```bash
curl -fsSL https://raw.githubusercontent.com/ZC-kf/asterism/main/install.sh | bash   # Windows: irm .../install.ps1 | iex
# 或：npx skills add ZC-kf/asterism --skill ai-project-stewardship -g -y
```

## 1）先体检（只读，不改项目）

```bash
python <技能目录>/scripts/stewardship_scan.py <你的项目> \
  --md <你的项目>/docs/stewardship/report-$(date +%F).md \
  --json <你的项目>/docs/stewardship/report-$(date +%F).json
```

看三样：

- **总分**（0–100）与等级：A 健康 / B 良好 / C 待整理 / D 要止血
- **P0 清单**：没有回滚点、没有测试这类「先止血」的事
- **Top 大文件**：下一轮减法轮的候选

## 2）一键嵌入（幂等）

```bash
python <技能目录>/scripts/stewardship_embed.py <你的项目> --copy-skill
```

生成：`docs/stewardship/report-<date>.md|json`、`STATUS-CARD.md`、`VISION.md`（北极星骨架）、`ACCEPTANCE.md`，
并在 `AGENTS.md` 写入维护段；`--copy-skill` 会把技能复制到 `<项目>/.agents/skills/`（跨 harness 通用；
Codex / Cursor / Gemini CLI / OpenCode / Copilot / Hermes 等都读；Hermes 对 git 仓库还要 `hermes skills trust <项目>`）。

## 3）填四张纸（约 15 分钟）

1. `docs/stewardship/STATUS-CARD.md` —— 现状卡（≤1 屏）：目标 / 怎么跑 / 结构 / 禁区 / 已知坑
2. `docs/stewardship/VISION.md` —— 北极星：3–5 条原则 + 禁区 + 诱惑测试（每条指一次真实提交）
3. `docs/stewardship/ACCEPTANCE.md` —— 5–10 条可判定的验收（命令 / 期望输出 / 截图；至少 1 条 E2E）
4. `docs/stewardship/report-<date>.md` —— 只看 P0；按它开第一张工单

## 4）下一次让 AI 干活：按工单来

1. 复制 `templates/round-brief.md`，填五栏：**What / Why / 禁区 / Done（+不退化）/ 预算**
2. 给 AI 的上下文 = **现状卡 + 相关文件 + 工单**（新会话，不拖旧聊天）
3. 干完要回执：改了什么 / 净增行 / 怎么验证 / 没做什么
4. **换一个干净会话验收**（或自己跑验收清单）→ 过 → commit；不过 → 回滚
5. 收工写四行交接进现状卡

## 5）节律

- **每 2 周（或每 5–8 轮）**：减法轮 —— 只删不加，验收通过 + 行数下降
- **每月**：复盘轮（会话记录里同一问题 ≥2 次才改 AGENTS.md，只减不增）+ 看中位成本曲线（`references/gates.md`）
- **每 30 天**：复扫 `stewardship_scan.py`，对比分数与 P0/P1 数量
- **每半年**：清掉过时的规则 / skills / hooks，裸跑一次，看新模型还缺什么

## 遇到项目已经在烂？

按 `references/adopt-playbook.md` 的 Adopt 六步走：**扫 → 判 → 止血 → 建制度 → 排雷 → 转节律**。
记住：Adopt 第一轮不改业务代码。
