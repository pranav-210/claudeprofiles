# Install Claude Profiles (including Multi-Persona QA) for Claude Code and Cursor
# Usage: .\install.ps1 [-Scope Project|Global|All] [-SkipMcp] [-ForceMcp] [-DryRun] [-Validate]

param(
    [ValidateSet('Project', 'Global', 'All')]
    [string]$Scope = 'All',
    [switch]$SkipMcp,
    [switch]$ForceMcp,
    [switch]$DryRun,
    [switch]$Validate
)

$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot

function Get-Python {
    foreach ($candidate in @('python', 'python3', 'py')) {
        $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($cmd) {
            # Skip the Microsoft Store WindowsApps alias stub (exits 9009, does nothing).
            if ($cmd.Source -and $cmd.Source -like '*WindowsApps*') { continue }
            return $candidate
        }
    }
    return $null
}

function Invoke-Python {
    param([string[]]$Arguments, [string]$What)
    $python = Get-Python
    if (-not $python) {
        throw "Python not found - required for $What. Install Python 3 or run the script under scripts\ manually."
    }
    & $python @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$What failed (exit code $LASTEXITCODE). Aborting."
    }
}

function Install-Profiles {
    param([string]$ProfileScope)
    $deployScript = Join-Path $src 'scripts\deploy_profiles.py'
    if (-not (Test-Path $deployScript)) {
        throw "Profile deploy script not found: $deployScript"
    }
    $deployArgs = @($deployScript, '--repo-root', $src, '--scope', $ProfileScope)
    if ($DryRun) { $deployArgs += '--dry-run' }
    Invoke-Python -Arguments $deployArgs -What 'profile deployment'
}

function Install-Mcp {
    param([string]$McpScope)
    $mergeScript = Join-Path $src 'scripts\merge_mcp.py'
    if (-not (Test-Path $mergeScript)) {
        Write-Warning "MCP merge script not found: $mergeScript"
        return
    }
    $mcpArgs = @($mergeScript, '--repo-root', $src, '--scope', $McpScope)
    if ($ForceMcp) { $mcpArgs += '--force' }
    if ($DryRun) { $mcpArgs += '--dry-run' }
    Invoke-Python -Arguments $mcpArgs -What 'MCP configuration'
}

$scopeArg = switch ($Scope) {
    'Global' { 'global' }
    'Project' { 'project' }
    default { 'all' }
}

if ($Validate) {
    Invoke-Python -Arguments @((Join-Path $src 'scripts\deploy_profiles.py'), '--repo-root', $src, '--validate') -What 'profile validation'
    Write-Host 'Validation complete.'
    return
}

Install-Profiles -ProfileScope $scopeArg

if (-not $SkipMcp) {
    Install-Mcp -McpScope $scopeArg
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

if ($DryRun) {
    Write-Host 'Dry run complete - no files were written.'
} else {
    Write-Host 'Done. Restart Claude Code / Cursor chat sessions to pick up changes.'
}
