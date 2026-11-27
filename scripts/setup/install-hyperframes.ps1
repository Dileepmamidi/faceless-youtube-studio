$ErrorActionPreference="Stop"
Write-Host "This adds the official HyperFrames Claude Code marketplace and installs the plugin."
$ok=Read-Host "Has the user explicitly approved this install? Type YES"
if ($ok -cne "YES") { Write-Host "Cancelled; no changes made."; exit 0 }
claude plugin marketplace add heygen-com/hyperframes
if ($LASTEXITCODE -ne 0) { throw "Marketplace add failed" }
claude plugin install hyperframes@hyperframes
if ($LASTEXITCODE -ne 0) { throw "Plugin install failed" }
Write-Host "Verify with: claude plugin details hyperframes"
