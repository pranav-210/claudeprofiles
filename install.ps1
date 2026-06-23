# Install Claude Profiles (including Multi-Persona QA) for Claude Code and Cursor
# Usage: .\install.ps1 [-Scope Project|Global|All]

param(
    [ValidateSet('Project', 'Global', 'All')]
    [string]$Scope = 'All'
)

$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
$profiles = @('pm','tpm','ba','architect','techlead','ux','ui','engineer','specialized-engineer','debugger','qa','qa-classic','sdet')

function Install-Claude {
    param([string]$CommandsDir, [string]$QaDir)
    New-Item -ItemType Directory -Force -Path $CommandsDir | Out-Null
    foreach ($p in $profiles) {
        Copy-Item -Path (Join-Path $src "$p.md") -Destination (Join-Path $CommandsDir "$p.md") -Force
    }
    if (Test-Path $QaDir) { Remove-Item -Path $QaDir -Recurse -Force }
    Copy-Item -Path (Join-Path $src 'qa') -Destination $QaDir -Recurse -Force
    Write-Host "Claude: $CommandsDir + $QaDir"
}

function Install-Cursor {
    param([string]$SkillsDir)
    $qaSkill = Join-Path $SkillsDir 'qa'
    $qaClassicSkill = Join-Path $SkillsDir 'qa-classic'
    New-Item -ItemType Directory -Force -Path (Join-Path $qaSkill 'personas') | Out-Null
    New-Item -ItemType Directory -Force -Path $qaClassicSkill | Out-Null
    Copy-Item -Path (Join-Path $src 'cursor\qa\SKILL.md') -Destination (Join-Path $qaSkill 'SKILL.md') -Force
    Copy-Item -Path (Join-Path $src 'cursor\qa-classic\SKILL.md') -Destination (Join-Path $qaClassicSkill 'SKILL.md') -Force
    Copy-Item -Path (Join-Path $src 'qa\personas\*') -Destination (Join-Path $qaSkill 'personas') -Force
    Write-Host "Cursor: $SkillsDir (qa + qa-classic skills)"
}

if ($Scope -eq 'Global' -or $Scope -eq 'All') {
    Install-Claude -CommandsDir (Join-Path $env:USERPROFILE '.claude\commands') -QaDir (Join-Path $env:USERPROFILE '.claude\qa')
    Install-Cursor -SkillsDir (Join-Path $env:USERPROFILE '.cursor\skills')
}

if ($Scope -eq 'Project' -or $Scope -eq 'All') {
    Install-Claude -CommandsDir (Join-Path $src '.claude\commands') -QaDir (Join-Path $src '.claude\qa')
    Install-Cursor -SkillsDir (Join-Path $src '.cursor\skills')
}

Write-Host 'Done. Restart Claude Code / Cursor chat sessions to pick up changes.'
