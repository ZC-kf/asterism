# Asterism 星群 · ai-project-stewardship — universal installer (Windows PowerShell 5+, pwsh 7+)
#
#   irm https://raw.githubusercontent.com/ZC-kf/asterism/main/install.ps1 | iex
#   .\install.ps1                 # install globally for every harness found on this machine
#   .\install.ps1 -Project        # install into the current project (.agents/skills) + embed
#   .\install.ps1 -Only codex,cursor,agents
#   .\install.ps1 -Dir <path>      # also copy the skill into any custom skill dir (any harness)
#   .\install.ps1 -RuleFile <path> # also write the default rule block into any custom file
#   .\install.ps1 -NoRule
#   .\install.ps1 -DryRun
#   .\install.ps1 -Uninstall
param(
    [switch]$Project,
    [string]$Only = "",
    [string]$Dir = "",
    [string]$RuleFile = "",
    [switch]$NoRule,
    [switch]$DryRun,
    [switch]$Uninstall
)
$ErrorActionPreference = "Stop"

$SkillName = "ai-project-stewardship"
$RepoSlug  = "ZC-kf/asterism"
$Ref       = if ($env:ASTERISM_REF) { $env:ASTERISM_REF } else { "main" }
$ZipUrl    = "https://codeload.github.com/$RepoSlug/zip/refs/heads/$Ref"
$MarkStart = "<!-- ai-project-stewardship:global-start -->"
$MarkEnd   = "<!-- ai-project-stewardship:global-end -->"
$HomeDir   = $env:USERPROFILE
if (-not $HomeDir) { $HomeDir = $HOME }
$HermesHome = if ($env:HERMES_HOME) { $env:HERMES_HOME } else { Join-Path $HomeDir ".hermes" }

function Say([string]$m) { Write-Host $m }
function Selected([string]$id) {
    if (-not $Only) { return $true }
    return ("," + $Only + ",").Contains("," + $id + ",")
}

# ---------- locate (or download) the skill payload ----------
$Src = $env:ASTERISM_SRC
if (-not $Src) {
    $here = $null
    if ($PSScriptRoot) { $here = $PSScriptRoot }
    elseif ($MyInvocation.MyCommand.Path) { $here = Split-Path -Parent $MyInvocation.MyCommand.Path }
    if ($here) {
        $cand = Join-Path $here "skills\$SkillName"
        if (Test-Path $cand) { $Src = $cand }
    }
}
if (-not $Src) {
    Say "-> downloading $RepoSlug@$Ref ..."
    $tmp = Join-Path $env:TEMP ("asterism-" + [guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    $zip = Join-Path $tmp "repo.zip"
    Invoke-WebRequest -UseBasicParsing -Uri $ZipUrl -OutFile $zip
    Expand-Archive -Path $zip -DestinationPath $tmp -Force
    $found = Get-ChildItem -Path $tmp -Recurse -Directory -Filter $SkillName |
             Where-Object { $_.FullName -match "\\skills\\" } | Select-Object -First 1
    if (-not $found) { throw "skill payload not found in archive" }
    $Src = $found.FullName
}

# ---------- rule block ----------
$RuleBody = @'
## 默认长任务技能：ai-project-stewardship（Asterism · 星群）

- 开发 / 重构 / 清理 / 维护 / 跨多轮的长期任务：开工前先加载技能 `ai-project-stewardship`，读它的 `SKILL.md` 全文。
- 项目里有 `docs/stewardship/STATUS-CARD.md` / `VISION.md` 就先读现状卡和北极星；没有就先体检（`scripts/stewardship_scan.py`）再按 Adopt 流程走。
- 铁律：没有基线不开工 · 每轮一张工单（what / why / 禁区 / done）· 一轮一事一 commit · 验收者 ≠ 作者 · 只加不删 = 欠债 · 同一处两次不过就整块重写 · 规矩进工具不靠形容词 · 北极星优先于直觉 · 少信 AI 自写单测（E2E 为准）。
- Default long-task skill: load `ai-project-stewardship` (read its SKILL.md in full) before any multi-round development or cleanup work; read `docs/stewardship/STATUS-CARD.md` and `VISION.md` first when present.
'@
$Block = $MarkStart + "`n" + $RuleBody.TrimEnd() + "`n" + $MarkEnd

function Copy-Skill([string]$dest) {
    if ($DryRun) { Say "  [dry] copy -> $dest"; return }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item -Path (Join-Path $Src "*") -Destination $dest -Recurse -Force
    $pyc = Join-Path $dest "scripts\__pycache__"
    if (Test-Path $pyc) { Remove-Item -Recurse -Force $pyc }
    Say "  OK $dest"
}

function Write-Block([string]$file) {
    if ($DryRun) { Say "  [dry] rule -> $file"; return }
    $dir = Split-Path -Parent $file
    if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    if (Test-Path $file) {
        $raw = [System.IO.File]::ReadAllText($file)
        $s = $raw.IndexOf($MarkStart); $e = $raw.IndexOf($MarkEnd)
        if ($s -ge 0 -and $e -gt $s) {
            $eEnd = $e + $MarkEnd.Length
            $new = $raw.Substring(0, $s) + $Block + $raw.Substring($eEnd)
            [System.IO.File]::WriteAllText($file, $new, (New-Object System.Text.UTF8Encoding($false)))
            Say "  refresh $file"
        } else {
            $new = $raw.TrimEnd() + "`n`n" + $Block + "`n"
            [System.IO.File]::WriteAllText($file, $new, (New-Object System.Text.UTF8Encoding($false)))
            Say "  OK $file"
        }
    } else {
        [System.IO.File]::WriteAllText($file, $Block + "`n", (New-Object System.Text.UTF8Encoding($false)))
        Say "  OK $file"
    }
}

function Remove-Block([string]$file) {
    if (-not (Test-Path $file)) { return }
    $raw = [System.IO.File]::ReadAllText($file)
    $s = $raw.IndexOf($MarkStart); $e = $raw.IndexOf($MarkEnd)
    if ($s -lt 0 -or $e -lt 0) { return }
    if ($DryRun) { Say "  [dry] strip block <- $file"; return }
    $eEnd = $e + $MarkEnd.Length
    $new = ($raw.Substring(0, $s) + $raw.Substring($eEnd)).TrimEnd() + "`n"
    [System.IO.File]::WriteAllText($file, $new, (New-Object System.Text.UTF8Encoding($false)))
    Say "  strip $file"
}

function Write-CursorRule {
    $file = Join-Path $HomeDir ".cursor\rules\ai-project-stewardship.mdc"
    if ($DryRun) { Say "  [dry] rule -> $file"; return }
    $dir = Split-Path -Parent $file
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    $mdc = "---`ndescription: ai-project-stewardship — AI 长期项目维护制度（默认长任务技能）`nalwaysApply: true`n---`n" + $Block + "`n"
    [System.IO.File]::WriteAllText($file, $mdc, (New-Object System.Text.UTF8Encoding($false)))
    Say "  OK $file"
}

function Add-HermesAutoLoad {
    $hermes = Get-Command hermes -ErrorAction SilentlyContinue
    if (-not $hermes) {
        Say "  . hermes CLI not on PATH - later run: hermes config set skills.auto_load '[""$SkillName""]'"
        return
    }
    try {
        $out = (& hermes config get skills.auto_load 2>$null | Out-String)
        $names = @()
        foreach ($line in ($out -split "`r?`n")) {
            if ($line -match '^\s*-\s*(.+?)\s*$') { $names += $Matches[1] }
        }
        if ($names -contains $SkillName) { Say "  . hermes skills.auto_load already has $SkillName"; return }
        if ($DryRun) { Say "  [dry] hermes config set skills.auto_load += $SkillName"; return }
        $names += $SkillName
        $json = "[" + (($names | ForEach-Object { '"' + $_ + '"' }) -join ",") + "]"
        & hermes config set skills.auto_load $json | Out-Null
        Say "  OK hermes skills.auto_load = $json"
    } catch {
        Say "  ! hermes auto_load failed - set it manually"
    }
}

# ---------- modes ----------
if ($Uninstall) {
    Say "Asterism · $SkillName -> uninstall (global)"
    $dirs = @(
        (Join-Path $HomeDir ".agents\skills\$SkillName"),
        (Join-Path $HomeDir ".codex\skills\$SkillName"),
        (Join-Path $HomeDir ".cursor\skills\$SkillName"),
        (Join-Path $HomeDir ".gemini\skills\$SkillName"),
        (Join-Path $HomeDir ".config\opencode\skills\$SkillName"),
        (Join-Path $HomeDir ".copilot\skills\$SkillName"),
        (Join-Path $HermesHome "skills\software-development\$SkillName")
    )
    if ($Dir) { $dirs += $Dir }
    foreach ($d in $dirs) {
        if (Test-Path $d) {
            if ($DryRun) { Say "  [dry] rm -rf $d" }
            else { Remove-Item -Recurse -Force $d; Say "  removed $d" }
        }
    }
    foreach ($f in @(
        (Join-Path $HomeDir ".codex\AGENTS.md"),
        (Join-Path $HomeDir ".gemini\GEMINI.md"),
        (Join-Path $HomeDir ".config\opencode\AGENTS.md"))) { Remove-Block $f }
    if ($RuleFile) { Remove-Block $RuleFile }
    $mdc = Join-Path $HomeDir ".cursor\rules\ai-project-stewardship.mdc"
    if (Test-Path $mdc) { if ($DryRun) { Say "  [dry] rm $mdc" } else { Remove-Item -Force $mdc; Say "  removed $mdc" } }
    Say "  . Hermes auto_load: remove manually from hermes config get skills.auto_load"
    return
}

if ($Project) {
    Say "Asterism · $SkillName -> project: $((Get-Location).Path)"
    Copy-Skill (Join-Path (Get-Location).Path ".agents\skills\$SkillName")
    $py = Get-Command python -ErrorAction SilentlyContinue
    if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
    if ($py) {
        if ($DryRun) { Say "  [dry] embed project" }
        else { & $py.Source (Join-Path $Src "scripts\stewardship_embed.py") (Get-Location).Path --quiet }
    } else {
        Say "  . python not found - later run: python <skill>\scripts\stewardship_embed.py ."
    }
    if (Get-Command hermes -ErrorAction SilentlyContinue) {
        Say "  . Hermes: run  hermes skills trust `"$((Get-Location).Path)`"  to activate the project-tier skill"
    }
    return
}

Say "Asterism · $SkillName -> global install ($Src)"

if ((Selected "agents") -or (-not $Only)) { Copy-Skill (Join-Path $HomeDir ".agents\skills\$SkillName") }
if ((Selected "codex") -and (Test-Path (Join-Path $HomeDir ".codex"))) { Copy-Skill (Join-Path $HomeDir ".codex\skills\$SkillName") }
if ((Selected "cursor") -and (Test-Path (Join-Path $HomeDir ".cursor"))) { Copy-Skill (Join-Path $HomeDir ".cursor\skills\$SkillName") }
if ((Selected "gemini") -and (Test-Path (Join-Path $HomeDir ".gemini"))) { Copy-Skill (Join-Path $HomeDir ".gemini\skills\$SkillName") }
if ((Selected "opencode") -and (Test-Path (Join-Path $HomeDir ".config\opencode"))) { Copy-Skill (Join-Path $HomeDir ".config\opencode\skills\$SkillName") }
if ((Selected "copilot") -and (Test-Path (Join-Path $HomeDir ".copilot"))) { Copy-Skill (Join-Path $HomeDir ".copilot\skills\$SkillName") }
if ($Dir) { Copy-Skill $Dir }
if ((Selected "hermes") -and (Test-Path $HermesHome)) {
    Copy-Skill (Join-Path $HermesHome "skills\software-development\$SkillName")
    Add-HermesAutoLoad
}

if (-not $NoRule) {
    if ((Selected "codex") -and (Test-Path (Join-Path $HomeDir ".codex"))) { Write-Block (Join-Path $HomeDir ".codex\AGENTS.md") }
    if ((Selected "gemini") -and (Test-Path (Join-Path $HomeDir ".gemini"))) { Write-Block (Join-Path $HomeDir ".gemini\GEMINI.md") }
    if ((Selected "opencode") -and (Test-Path (Join-Path $HomeDir ".config\opencode"))) { Write-Block (Join-Path $HomeDir ".config\opencode\AGENTS.md") }
    if ((Selected "cursor") -and (Test-Path (Join-Path $HomeDir ".cursor"))) { Write-CursorRule }
    if ($RuleFile) { Write-Block $RuleFile }
}

Say ""
Say "Done. 下次启动 harness 会话即可看到技能 $SkillName。"
Say "项目级接入：在项目目录执行  .\install.ps1 -Project  或  python <skill>\scripts\stewardship_embed.py . --copy-skill"
