# Install the Claude4Blender skills so Claude Code (and Codex, which reads ~/.agents/skills) can use them.
#   .\install_skills.ps1 -DryRun                      show what would be copied, change nothing
#   .\install_skills.ps1                              copy into ~\.claude\skills (skips skills that already exist)
#   .\install_skills.ps1 -Target both -Force          also ~\.agents\skills, and overwrite existing copies
#   .\install_skills.ps1 -Dest D:\some\folder         copy somewhere else (for testing)
#   .\install_skills.ps1 -Uninstall                   remove the copies this script installed
param(
  [ValidateSet('claude', 'agents', 'both')][string]$Target = 'claude',
  [string]$Dest,
  [switch]$Force, [switch]$DryRun, [switch]$Uninstall
)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$skills = 'claude4blender', 'blender-studio', 'blender-craft', 'hunyuan3d', 'unirig', 'dream-loop', 'saas-animation'
$dests = @()
if ($Dest) { $dests += $Dest } else {
  if ($Target -in 'claude', 'both') { $dests += Join-Path $HOME '.claude\skills' }
  if ($Target -in 'agents', 'both') { $dests += Join-Path $HOME '.agents\skills' }
}
foreach ($d in $dests) {
  foreach ($s in $skills) {
    $src = Join-Path $here $s; $dst = Join-Path $d $s
    if (-not (Test-Path (Join-Path $src 'SKILL.md'))) { Write-Warning "missing $src"; continue }
    if ($Uninstall) {
      if (Test-Path $dst) { Write-Host "remove $dst"; if (-not $DryRun) { Remove-Item -Recurse -Force $dst } }
      continue
    }
    if ((Test-Path $dst) -and -not $Force) { Write-Host "skip   $dst (exists; use -Force to replace)"; continue }
    Write-Host "copy   $s -> $dst"
    if ($DryRun) { continue }
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
    Copy-Item -Recurse -Force $src $dst
    Get-ChildItem -Recurse -Directory -Filter '__pycache__' $dst | Remove-Item -Recurse -Force
  }
}
if ($DryRun) { Write-Host '(dry run: nothing changed)' }
