$ErrorActionPreference="Stop"
$source = Join-Path $PSScriptRoot "..\skills\faceless-youtube-studio"
$destination = Join-Path $env:USERPROFILE ".claude\skills\faceless-youtube-studio"
Write-Host "This copies the Faceless YouTube Studio skill into your user Claude Code skills folder:"
Write-Host $destination
$ok=Read-Host "Has the user approved this local skill installation? Type YES"
if ($ok -cne "YES") { Write-Host "Cancelled; no changes made."; exit 0 }
New-Item -ItemType Directory -Force -Path (Split-Path $destination) | Out-Null
if (Test-Path $destination) {
  $backup = "$destination.backup-" + (Get-Date -Format "yyyyMMdd-HHmmss")
  Copy-Item $destination $backup -Recurse
  Write-Host "Existing skill backed up to $backup"
}
Copy-Item $source $destination -Recurse -Force
Write-Host "Skill copied. Restart Claude Code and invoke /faceless-youtube-studio"
