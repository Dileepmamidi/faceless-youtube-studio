<#
.SYNOPSIS
  Render a HyperFrames project to MP4 on the CPU with conservative, low-memory settings.
.DESCRIPTION
  - Uses the installed Chrome through HYPERFRAMES_BROWSER_PATH, so HyperFrames never downloads its own browser.
    If the variable is not set and Chrome is not found, the script stops and asks you to decide.
  - Never passes --gpu. CPU encoding is the safe default (NVENC needs a recent driver).
  - Refuses to overwrite an existing output file unless -Force is given.
  - Runs scripts/quality-control/check_video.py afterwards when Python is available.
  Rendering a full video can take minutes and a lot of RAM. Only run this after the user has approved a render.
.PARAMETER Project   Folder that holds the HyperFrames project (the one with index.html).
.PARAMETER Output    Output MP4 path.
.PARAMETER Quality   draft (fast, low quality), looks (CRF 16, default) or delivery (highest).
.PARAMETER Workers   Parallel Chrome workers. Default 1.
.PARAMETER DryRun    Print the command and exit.
#>
param(
  [Parameter(Mandatory = $true)][string]$Project,
  [Parameter(Mandatory = $true)][string]$Output,
  [ValidateSet("draft", "looks", "delivery")][string]$Quality = "looks",
  [int]$Workers = 1,
  [int]$Fps = 30,
  [string]$Launcher = "",
  [switch]$NoLowMemory,
  [switch]$Force,
  [switch]$DryRun
)
$ErrorActionPreference = "Stop"
$here = Split-Path $MyInvocation.MyCommand.Path -Parent
$repoRoot = Split-Path (Split-Path $here -Parent) -Parent

if (-not (Test-Path -LiteralPath (Join-Path $Project "index.html"))) { throw "No index.html in '$Project'. Pass the HyperFrames project folder." }
if ((Test-Path -LiteralPath $Output) -and -not $Force) { throw "Output exists: $Output. Choose another name or pass -Force." }

# browser: reuse the installed Chrome
if (-not ($env:HYPERFRAMES_BROWSER_PATH -and (Test-Path -LiteralPath $env:HYPERFRAMES_BROWSER_PATH))) {
  $candidates = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe")
  $found = $candidates | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
  if (-not $found) { throw "HYPERFRAMES_BROWSER_PATH is not set and Chrome was not found. HyperFrames would download its own browser (about 284 MB). Ask the user before allowing that." }
  $env:HYPERFRAMES_BROWSER_PATH = $found
}

# resolve the output to an absolute path now, because the render runs from inside the project folder
if ([System.IO.Path]::IsPathRooted($Output)) { $OutputAbs = [System.IO.Path]::GetFullPath($Output) }
else { $OutputAbs = [System.IO.Path]::GetFullPath((Join-Path (Get-Location).Path $Output)) }
$outFolder = Split-Path -Parent $OutputAbs
if (-not (Test-Path -LiteralPath $outFolder)) { New-Item -ItemType Directory -Path $outFolder -Force | Out-Null }

$renderArgs = @("render", ".", "-o", $OutputAbs, "--format", "mp4", "--quality", $Quality, "--fps", "$Fps", "--workers", "$Workers")
if (-not $NoLowMemory) { $renderArgs += "--low-memory-mode" }
# Launcher: path to an already installed HyperFrames launcher script (run with node). Without it, npx is used,
# which may fetch the HyperFrames package if it is not cached yet; only do that with the user's approval.
if ($Launcher) {
  if (-not (Test-Path -LiteralPath $Launcher)) { throw "Launcher not found: $Launcher" }
  $exe = "node"; $fullArgs = @($Launcher) + $renderArgs
} else { $exe = "npx"; $fullArgs = @("hyperframes") + $renderArgs }

Write-Host "Project : $Project"
Write-Host "Output  : $Output"
Write-Host "Browser : $env:HYPERFRAMES_BROWSER_PATH"
Write-Host "Command : $exe $($fullArgs -join ' ')"
if ($DryRun) { Write-Host "Dry run only. Nothing was rendered."; exit 0 }

$started = Get-Date
Push-Location $Project
try { & $exe @fullArgs; $code = $LASTEXITCODE } finally { Pop-Location }
if ($code -ne 0) { throw "Render failed with exit code $code." }
Write-Host ("Render finished in {0:N0} s" -f ((Get-Date) - $started).TotalSeconds)

$checker = Join-Path $repoRoot "scripts\quality-control\check_video.py"
if ((Get-Command python -ErrorAction SilentlyContinue) -and (Test-Path -LiteralPath $checker)) {
  Write-Host "Running automated video checks..."
  & python $checker $OutputAbs --require-audio
} else { Write-Host "Python or check_video.py not found; skipped the automated checks." }
