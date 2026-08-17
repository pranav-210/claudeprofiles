# Install Claude Profiles (including Multi-Persona QA) for Claude Code and Cursor
# Usage: .\install.ps1 [-Scope Project|Global|All] [-SkipMcp] [-ForceMcp]

param(
    [ValidateSet('Project', 'Global', 'All')]
    [string]$Scope = 'All',
    [switch]$SkipMcp,
    [switch]$ForceMcp
)

$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot

function Get-Python {
    foreach ($candidate in @('python', 'python3', 'py')) {
        if (Get-Command $candidate -ErrorAction SilentlyContinue) {
            return $candidate
        }
    }
    return $null
}

function Install-Profiles {
    param([string]$ProfileScope)
    $deployScript = Join-Path $src 'scripts\deploy_profiles.py'
    if (-not (Test-Path $deployScript)) {
        throw "Profile deploy script not found: $deployScript"
    }

    $python = Get-Python
    if (-not $python) {
        throw 'Python not found — required for profile deployment. Install Python 3 or run: python scripts/deploy_profiles.py'
    }

    & $python $deployScript --repo-root $src --scope $ProfileScope
}

function Install-Mcp {
    param([string]$McpScope)
    $mergeScript = Join-Path $src 'scripts\merge_mcp.py'
    if (-not (Test-Path $mergeScript)) {
        Write-Warning "MCP merge script not found: $mergeScript"
        return
    }

    $python = Get-Python
    if (-not $python) {
        Write-Warning 'Python not found — skipping MCP auto-configuration. Install Python 3 or run: python scripts/merge_mcp.py'
        return
    }

    $mcpArgs = @($mergeScript, '--repo-root', $src, '--scope', $McpScope)
    if ($ForceMcp) { $mcpArgs += '--force' }
    & $python @mcpArgs
}

$profileScope = switch ($Scope) {
    'Global' { 'global' }
    'Project' { 'project' }
    default { 'all' }
}

Install-Profiles -ProfileScope $profileScope

if (-not $SkipMcp) {
    $mcpScope = switch ($Scope) {
        'Global' { 'global' }
        'Project' { 'project' }
        default { 'all' }
    }
    Install-Mcp -McpScope $mcpScope
}

$claudeSkills = Join-Path $env:USERPROFILE '.claude\skills'
$cursorSkills = Join-Path $env:USERPROFILE '.cursor\skills'
if ($Scope -in @('Global', 'All')) {
    Write-Host "Claude Code skills: $claudeSkills"
    Write-Host "Cursor skills:      $cursorSkills"
}
if ($Scope -in @('Project', 'All')) {
    Write-Host "Project Claude skills: $(Join-Path $src '.claude\skills')"
    Write-Host "Project Cursor skills: $(Join-Path $src '.cursor\skills')"
}

Write-Host 'Done. Restart Claude Code / Cursor chat sessions to pick up changes.'
