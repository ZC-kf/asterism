# 扫描指标与评分口径（stewardship_scan）

> `scripts/stewardship_scan.py` 读什么、怎么算分、为什么这么算、哪里不准。
> 所有指标都是**启发式**：用于排优先级，不是质量判决。

## 扫描器做什么 / 不做什么

- 做：只读遍历项目（跳过 `.git`、依赖、构建产物、隐藏目录），输出 0–100 分 + 维度分 + P0/P1/P2 痛点清单（Markdown/JSON）。
- 不读：大于 2 MB 的文件、lock 文件、minified 文件（记录在 `skipped_big`）。
- 不做：不运行测试、不评估安全、不联网、不修改项目文件（除非 `--md/--json` 指定输出）。
- 依赖：Python 3.8+ 标准库；无第三方依赖。

```bash
python scripts/stewardship_scan.py <PROJECT> [--md PATH] [--json PATH] [--max-lines 300] [--top 10] [--quiet]
```

## 五个维度（合计 100）

### 1. 基线与回滚（25）

| 项 | 分 |
|---|---:|
| 是 git 仓库 | +8 |
| 存在基线 tag（匹配 `good-*` / `baseline*` / `stewardship-baseline*`） | +10 |
| 工作区干净（0 改动 +4；≤10 项 +2） | +4 |
| 有验收清单（ACCEPTANCE.md / 验收清单.md） | +3 |

### 2. 文档与交接（20）

| 项 | 分 |
|---|---:|
| 现状卡（STATUS-CARD.md，根 / docs / docs/stewardship） | +8 |
| 北极星 VISION.md（原则 + 禁区） | +4 |
| AGENTS.md / .hermes.md 存在（提到 stewardship +5，否则 +3） | +5 |
| README | +3 |

### 3. 验证（20）

| 项 | 分 |
|---|---:|
| 测试文件 ≥ 5 | +12（1–4 个 +8；0 个 0） |
| 测试行数 / 代码行数 ≥ 3% | +4 |
| 有 lint / 静检配置（eslint / ruff / biome / golangci / rubocop / pre-commit 等根目录配置） | +4 |

测试文件识别：路径含 `test/tests/__tests__/spec`，或文件名匹配 `test_*` / `*_test.*` / `*.test.*` / `*.spec.*`。
E2E 识别：测试文件路径里含 `e2e` / `smoke` / `acceptance`（只用于发现提示，不加分）。

### 4. 防膨胀（20）

起始 20，扣分：

| 项 | 扣分 |
|---|---:|
| 超过 `--max-lines`（默认 300）的文件：每个 -4（上限 -12） | ≤ -12 |
| 最大文件 > 1000 行 -4；> 600 行 -2 | ≤ -4 |
| 疑似重复块（8 行滑窗重复，启发式） | -4 |
| 热点文件：近 60 次提交内单个代码文件被改 ≥ 50% 的提交 | -3 |

重复检测在分析 250,000 行后停止（结果偏保守，JSON 里 `duplication.capped=true`）。

### 5. 注释卫生（15）

起始 15，扣分：

| 项 | 扣分 |
|---|---:|
| 注释里含日期（`20xx-xx`/`20xx年x月`） | -4 |
| 疑似被注释掉的代码（注释里出现 `=`/`(`/`;`/`{`） | -4 |
| TODO/FIXME 密度 > 2 条 / KLOC | -3 |
| 注释行 / 代码行 > 30% | -2 |

## 等级与病期

| 分数 | 等级 | 病期 | 含义 |
|---:|---|---|---|
| 85–100 | A | 健康 | 转常规轮次，保持节律 |
| 70–84 | B | 良好 | 补 P1 |
| 50–69 | C | 待整理 | 先补基线 + 制度，再排雷 |
| < 50 | D | 要止血 | 本轮只做 P0，不加功能 |

**分数低 ≠ 项目坏**：它只量「长期维护制度」的缺口。一个能跑的大项目可以因为没基线 tag、没现状卡、大文件多而得 D —— 这正是 Adopt 要补的东西。

## 发现（findings）怎么来

| id | 级别 | 触发 |
|---|---|---|
| no-git | P0 | 非 git 仓库 |
| no-baseline-tag | P0 | git 但没有基线 tag |
| dirty-worktree | P0/P1 | 未提交改动 > 20 项 / 1–20 项 |
| no-tests | P0 | 测试文件 = 0 |
| no-status-card | P1 | 无现状卡 |
| no-vision | P1 | 无北极星 VISION.md |
| no-agents-rules | P1 | 无 AGENTS/.hermes.md 或未提 stewardship |
| no-acceptance | P1 | 无验收清单 |
| over-max-files | P1 | 有文件超 `--max-lines` |
| giant-file | P1 | 最大文件 > 1000 行 |
| dated-comments | P1 | 注释含日期 |
| commented-code | P1 | 注释里疑似代码 |
| duplicates | P1 | 重复 8 行块 > 0 |
| no-lint-gate | P2 | 有代码但根目录无 lint / 静检配置 |
| no-e2e | P2 | 有测试文件但无 e2e / smoke / acceptance 命名 |
| hot-file | P2 | 近 60 次提交里某代码文件被改 ≥ 40% 的提交（≥10 次提交才判） |
| comment-heavy | P2 | 注释占比 > 30% |
| todo-high | P2 | TODO 密度 > 2/KLOC |
| no-readme | P2 | 无 README |

## 已知局限

- **注释/重复检测是启发式的**：字符串里的 `#`、URL 里的 `=`、数据文件里的重复行都可能误报。读证据再决定。
- **不跑测试**：只数测试文件，不知道测试是否通过（运行测试是验收步骤的事）。
- **语言覆盖有限**：注释识别主要覆盖 py/js/ts/go/rs/java/c/cpp/cs/php/rb/sql/html/css/sh/ps1/bat 等。
- **单文件 2 MB 上限**：超大文件（数据、生成物）只记录不统计。
- **不判断「对不对」**：只测维护制度缺口，不评估功能/安全/性能。
- **热点只看近 60 次提交、只看代码扩展名**：文档反复改动（验收清单 / CHANGELOG）不算热点。
- **lint 配置只看根目录**：嵌套子项目的 lint 配置可能漏判；`package.json` 只看 `eslintConfig` 或含 `lint` 的 script。
- **成本**：中位成本曲线要交给编程 AI 去统计（报告里附了提示词），扫描器不算。

## 想改阈值？

直接改脚本顶部常量或 `compute_scores()`（权重 25/20/20/20/15，总计 100）。改完跑一遍自己的项目确认分数量级合理，再提交。
