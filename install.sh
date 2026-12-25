#!/usr/bin/env bash
# Asterism 星群 · ai-project-stewardship — universal installer (macOS / Linux / Git Bash / WSL)
#
#   curl -fsSL https://raw.githubusercontent.com/ZC-kf/asterism/main/install.sh | bash
#   ./install.sh                 # install globally for every harness found on this machine
#   ./install.sh --project       # install into the current project (.agents/skills) + embed
#   ./install.sh --only codex,cursor,agents
#   ./install.sh --dir <path>        # also copy the skill into any custom skill dir (any harness)
#   ./install.sh --rule-file <path>  # also write the default rule block into any custom file
#   ./install.sh --no-rule       # skip the global default-rule blocks
#   ./install.sh --dry-run       # show what would happen
#   ./install.sh --uninstall     # remove global copies + rule blocks
#
# Windows PowerShell: use install.ps1 instead.
set -euo pipefail

SKILL_NAME="ai-project-stewardship"
REPO_SLUG="ZC-kf/asterism"
REPO_REF="${ASTERISM_REF:-main}"
TARBALL="https://codeload.github.com/${REPO_SLUG}/tar.gz/refs/heads/${REPO_REF}"
MARK_START="<!-- ai-project-stewardship:global-start -->"
MARK_END="<!-- ai-project-stewardship:global-end -->"

PROJECT=0; DRY=0; NO_RULE=0; UNINSTALL=0; QUIET=0; ONLY=""; EXTRA_DIR=""; EXTRA_RULE=""

while [ $# -gt 0 ]; do
  case "$1" in
    --project|-p) PROJECT=1 ;;
    --dry-run|-n) DRY=1 ;;
    --no-rule) NO_RULE=1 ;;
    --uninstall) UNINSTALL=1 ;;
    --quiet|-q) QUIET=1 ;;
    --only=*) ONLY="${1#*=}" ;;
    --only) ONLY="${2:-}"; shift ;;
    --dir) EXTRA_DIR="${2:-}"; shift ;;
    --rule-file) EXTRA_RULE="${2:-}"; shift ;;
    -h|--help) echo "usage: install.sh [--project] [--only a,b] [--dir path] [--rule-file path] [--no-rule] [--dry-run] [--uninstall]"; exit 0 ;;
    *) echo "unknown option: $1 (try --help)" >&2; exit 2 ;;
  esac
  shift
done

say() { [ "$QUIET" = "1" ] || echo "$@"; }
have() { command -v "$1" >/dev/null 2>&1; }
native_path() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1" 2>/dev/null || printf '%s' "$1"; else printf '%s' "$1"; fi; }
selected() { [ -z "$ONLY" ] && return 0; case ",$ONLY," in *",$1,"*) return 0;; *) return 1;; esac; }

# ---------- locate (or download) the skill payload ----------
SRC="${ASTERISM_SRC:-}"
if [ -z "$SRC" ] && [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]:-}" ]; then
  HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  [ -d "$HERE/skills/$SKILL_NAME" ] && SRC="$HERE/skills/$SKILL_NAME"
fi
if [ -z "$SRC" ]; then
  have curl || { echo "! need curl (or git clone the repo and run ./install.sh)" >&2; exit 1; }
  TMP="$(mktemp -d 2>/dev/null || mktemp -d -t asterism)"
  trap 'rm -rf "$TMP"' EXIT
  TMPN="$(native_path "$TMP")"
  say "→ downloading ${REPO_SLUG}@${REPO_REF} …"
  curl -fsSL "$TARBALL" -o "$TMPN/repo.tgz" || { echo "! download failed — check network (codeload.github.com) or git clone the repo then ./install.sh" >&2; exit 1; }
  tar -xzf "$TMP/repo.tgz" -C "$TMP"
  SRC="$(find "$TMP" -maxdepth 4 -type d -path "*/skills/$SKILL_NAME" | head -1)"
  [ -n "$SRC" ] || { echo "! skill payload not found in tarball" >&2; exit 1; }
fi

# ---------- rule block (global default) ----------
RULE_BLOCK="$(cat <<'EOF'
## 默认长任务技能：ai-project-stewardship（Asterism · 星群）

- 开发 / 重构 / 清理 / 维护 / 跨多轮的长期任务：开工前先加载技能 `ai-project-stewardship`，读它的 `SKILL.md` 全文。
- 项目里有 `docs/stewardship/STATUS-CARD.md` / `VISION.md` 就先读现状卡和北极星；没有就先体检（`scripts/stewardship_scan.py`）再按 Adopt 流程走。
- 铁律：没有基线不开工 · 每轮一张工单（what / why / 禁区 / done）· 一轮一事一 commit · 验收者 ≠ 作者 · 只加不删 = 欠债 · 同一处两次不过就整块重写 · 规矩进工具不靠形容词 · 北极星优先于直觉 · 少信 AI 自写单测（E2E 为准）。
- Default long-task skill: load `ai-project-stewardship` (read its SKILL.md in full) before any multi-round development or cleanup work; read `docs/stewardship/STATUS-CARD.md` and `VISION.md` first when present.
EOF
)"
BLOCK="$(printf '%s\n%s\n%s' "$MARK_START" "$RULE_BLOCK" "$MARK_END")"

# ---------- helpers ----------
copy_skill() {
  local dest="$1"
  if [ "$DRY" = "1" ]; then say "  [dry] copy → $dest"; return 0; fi
  mkdir -p "$dest"
  cp -R "$SRC/." "$dest/"
  rm -rf "$dest/scripts/__pycache__" 2>/dev/null || true
  say "  ✓ $dest"
}

write_block() {
  local file="$1"
  if [ "$DRY" = "1" ]; then say "  [dry] rule → $file"; return 0; fi
  mkdir -p "$(dirname "$file")"
  if [ -f "$file" ] && grep -qF "$MARK_START" "$file"; then
    local s e
    s="$(grep -nF "$MARK_START" "$file" | head -1 | cut -d: -f1)"
    e="$(grep -nF "$MARK_END" "$file" | head -1 | cut -d: -f1)"
    { if [ "$s" -gt 1 ]; then head -n $((s-1)) "$file"; fi; printf '%s\n' "$BLOCK"; tail -n +$((e+1)) "$file"; } > "$file.tmp"
    mv "$file.tmp" "$file"
    say "  ↻ $file"
  else
    if [ -f "$file" ]; then printf '\n%s\n' "$BLOCK" >> "$file"; else printf '%s\n' "$BLOCK" > "$file"; fi
    say "  ✓ $file"
  fi
}

remove_block() {
  local file="$1"
  [ -f "$file" ] || return 0
  grep -qF "$MARK_START" "$file" || return 0
  if [ "$DRY" = "1" ]; then say "  [dry] strip block ← $file"; return 0; fi
  local s e
  s="$(grep -nF "$MARK_START" "$file" | head -1 | cut -d: -f1)"
  e="$(grep -nF "$MARK_END" "$file" | head -1 | cut -d: -f1)"
  { if [ "$s" -gt 1 ]; then head -n $((s-1)) "$file"; fi; tail -n +$((e+1)) "$file"; } > "$file.tmp"
  mv "$file.tmp" "$file"
  say "  ✂ $file"
}

write_cursor_rule() {
  local file="$HOME/.cursor/rules/ai-project-stewardship.mdc"
  if [ "$DRY" = "1" ]; then say "  [dry] rule → $file"; return 0; fi
  mkdir -p "$(dirname "$file")"
  {
    printf '%s\n' "---"
    printf '%s\n' "description: ai-project-stewardship — AI 长期项目维护制度（默认长任务技能）"
    printf '%s\n' "alwaysApply: true"
    printf '%s\n' "---"
    printf '%s\n' "$BLOCK"
  } > "$file"
  say "  ✓ $file"
}

hermes_auto_load() {
  if ! have hermes; then
    say "  · hermes CLI not on PATH — later run: hermes config set skills.auto_load '[\"$SKILL_NAME\"]'"
    return 0
  fi
  local cur json
  cur="$(hermes config get skills.auto_load 2>/dev/null | tr -d '\r' | sed -n 's/^[[:space:]]*-[[:space:]]*//p' | tr '\n' ' ')"
  case " $cur " in *" $SKILL_NAME "*) say "  · hermes skills.auto_load 已包含 $SKILL_NAME"; return 0;; esac
  if [ "$DRY" = "1" ]; then say "  [dry] hermes config set skills.auto_load += $SKILL_NAME"; return 0; fi
  json="$(printf '%s\n' "$cur" "$SKILL_NAME" | tr ' ' '\n' | sed '/^$/d' | awk '{printf "%s\"%s\"", (NR>1?",":""), $0}')"
  json="[$json]"
  if hermes config set skills.auto_load "$json" >/dev/null 2>&1; then
    say "  ✓ hermes skills.auto_load = $json"
  else
    say "  ! hermes config set 失败 — 请手动执行: hermes config set skills.auto_load '$json'"
  fi
}

# ---------- modes ----------
HH="${HERMES_HOME:-$HOME/.hermes}"

if [ "$UNINSTALL" = "1" ]; then
  say "Asterism · $SKILL_NAME → uninstall (global)"
  for d in "$HOME/.agents/skills/$SKILL_NAME" "$HOME/.codex/skills/$SKILL_NAME" \
           "$HOME/.cursor/skills/$SKILL_NAME" "$HOME/.gemini/skills/$SKILL_NAME" "$HOME/.config/opencode/skills/$SKILL_NAME" \
           "$HOME/.copilot/skills/$SKILL_NAME" "$HH/skills/software-development/$SKILL_NAME" ${EXTRA_DIR:+"$EXTRA_DIR"}; do
    [ -d "$d" ] || continue
    if [ "$DRY" = "1" ]; then say "  [dry] rm -rf $d"; else rm -rf "$d"; say "  ✂ $d"; fi
  done
  for f in "$HOME/.codex/AGENTS.md" "$HOME/.gemini/GEMINI.md" "$HOME/.config/opencode/AGENTS.md" "$HOME/.cursor/rules/ai-project-stewardship.mdc" ${EXTRA_RULE:+"$EXTRA_RULE"}; do
    remove_block "$f"
    case "$f" in *.mdc) [ -f "$f" ] && [ "$DRY" != "1" ] && rm -f "$f" ;; esac
  done
  say "  · Hermes auto_load: 自行从 hermes config get skills.auto_load 移除（或 hermes config set skills.auto_load '[]'）"
  exit 0
fi

if [ "$PROJECT" = "1" ]; then
  say "Asterism · $SKILL_NAME → project: $PWD"
  copy_skill "$PWD/.agents/skills/$SKILL_NAME"
  PY=""
  if have python3; then PY="python3"; elif have python; then PY="python"; elif have py; then PY="py -3"; fi
  if [ -n "$PY" ]; then
    if [ "$DRY" = "1" ]; then say "  [dry] embed $PWD"; else $PY "$(native_path "$SRC/scripts/stewardship_embed.py")" "$(native_path "$PWD")" --quiet; fi
  else
    say "  · python not found — later run: python <skill>/scripts/stewardship_embed.py ."
  fi
  have hermes && say "  · Hermes: run  hermes skills trust \"$PWD\"  to activate the project-tier skill"
  exit 0
fi

say "Asterism · $SKILL_NAME → global install ($SRC)"

# 1) shared Agent Skills dir — read by Codex, Cursor, Gemini CLI, OpenCode, Copilot, goose, Amp…
if selected agents || [ -z "$ONLY" ]; then
  copy_skill "$HOME/.agents/skills/$SKILL_NAME"
fi

# 2) per-harness user dirs (only when the harness is present)
if selected codex  && [ -d "$HOME/.codex" ];  then copy_skill "$HOME/.codex/skills/$SKILL_NAME"; fi
if selected cursor && [ -d "$HOME/.cursor" ]; then copy_skill "$HOME/.cursor/skills/$SKILL_NAME"; fi
if selected gemini && [ -d "$HOME/.gemini" ]; then copy_skill "$HOME/.gemini/skills/$SKILL_NAME"; fi
if selected opencode && [ -d "$HOME/.config/opencode" ]; then copy_skill "$HOME/.config/opencode/skills/$SKILL_NAME"; fi
if selected copilot && [ -d "$HOME/.copilot" ]; then copy_skill "$HOME/.copilot/skills/$SKILL_NAME"; fi
# 2b) any other harness: pass its skill dir via --dir <path>
if [ -n "$EXTRA_DIR" ]; then copy_skill "$EXTRA_DIR"; fi

# 3) Hermes (profile skill + skills.auto_load)
if selected hermes && [ -d "$HH" ]; then
  copy_skill "$HH/skills/software-development/$SKILL_NAME"
  hermes_auto_load
fi

# 4) global default-rule blocks (so the skill is used by default for long tasks)
if [ "$NO_RULE" != "1" ]; then
  if selected codex  && [ -d "$HOME/.codex" ];  then write_block "$HOME/.codex/AGENTS.md"; fi
  if selected gemini && [ -d "$HOME/.gemini" ]; then write_block "$HOME/.gemini/GEMINI.md"; fi
  if selected opencode && [ -d "$HOME/.config/opencode" ]; then write_block "$HOME/.config/opencode/AGENTS.md"; fi
  if selected cursor && [ -d "$HOME/.cursor" ]; then write_cursor_rule; fi
  if [ -n "$EXTRA_RULE" ]; then write_block "$EXTRA_RULE"; fi
fi

say ""
say "Done. 已装好的 harness 下次启动会话即可看到技能 ai-project-stewardship。"
say "项目级接入：进项目目录执行  ./install.sh --project  或  python <skill>/scripts/stewardship_embed.py . --copy-skill"
