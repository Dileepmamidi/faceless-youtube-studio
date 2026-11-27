<#
.SYNOPSIS
  Inspect this computer for the Faceless YouTube Studio and recommend render settings.
.DESCRIPTION
  Read-only except for writing one JSON report. Installs nothing, downloads nothing, sends nothing anywhere.
  Tests whether the hardware H.264 encoder (NVENC) really works by encoding one second of test video to nowhere.
.PARAMETER OutFile
  Where to write the JSON report (default: system-report.json in the current folder). The report is local and ignored by git.
#>
param([string]$OutFile = "system-report.json")
$ErrorActionPreference = "Continue"

function Get-ToolInfo([string]$name, [string]$versionArg = "--version") {
  $cmd = Get-Command $name -ErrorAction SilentlyContinue
  if (-not $cmd) { return [ordered]@{ found = $false } }
  $ver = ""
  try { $ver = (& $cmd.Source $versionArg 2>&1 | Select-Object -First 1 | Out-String).Trim() } catch { }
  return [ordered]@{ found = $true; path = $cmd.Source; version = $ver }
}

$os  = Get-CimInstance Win32_OperatingSystem
$cs  = Get-CimInstance Win32_ComputerSystem
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$ramTotal = [math]::Round($cs.TotalPhysicalMemory / 1GB, 1)
$ramFree  = [math]::Round($os.FreePhysicalMemory / 1MB, 2)
$driveName = (Get-Location).Drive.Name
$diskFree = $null
if ($driveName) { $diskFree = [math]::Round((Get-PSDrive -Name $driveName).Free / 1GB, 1) }

$gpus = @()
Get-CimInstance Win32_VideoController | ForEach-Object {
  $gpus += [ordered]@{ name = $_.Name; adapter_ram_gb_reported = $(if ($_.AdapterRAM) { [math]::Round($_.AdapterRAM / 1GB, 1) } else { $null }); driver = $_.DriverVersion }
}
$nvidia = $null
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
  $nvidia = (nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>&1 | Out-String).Trim()
}

$tools = [ordered]@{
  git = Get-ToolInfo "git"; node = Get-ToolInfo "node"; npm = Get-ToolInfo "npm"; python = Get-ToolInfo "python"
  ffmpeg = Get-ToolInfo "ffmpeg" "-version"; ffprobe = Get-ToolInfo "ffprobe" "-version"; claude = Get-ToolInfo "claude"
}

# browser: the environment variable first, then the usual Chrome locations
$browser = [ordered]@{ env_var = $env:HYPERFRAMES_BROWSER_PATH; env_var_valid = $false; detected = $null }
if ($env:HYPERFRAMES_BROWSER_PATH -and (Test-Path -LiteralPath $env:HYPERFRAMES_BROWSER_PATH)) { $browser.env_var_valid = $true }
foreach ($p in @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe")) {
  if ($p -and (Test-Path -LiteralPath $p)) { $browser.detected = $p; break }
}

# encoders
$encoderList = ""
if ($tools.ffmpeg.found) { $encoderList = (& ffmpeg -hide_banner -encoders 2>&1 | Out-String) }
$encoders = [ordered]@{
  libx264_listed = ($encoderList -match "libx264"); h264_nvenc_listed = ($encoderList -match "h264_nvenc")
  h264_qsv_listed = ($encoderList -match "h264_qsv"); h264_amf_listed = ($encoderList -match "h264_amf")
  nvenc_works = $null; nvenc_message = ""
}
if ($encoders.h264_nvenc_listed) {
  $msg = (& ffmpeg -hide_banner -loglevel error -f lavfi -i "color=c=gray:s=1280x720:r=30:d=1" -c:v h264_nvenc -pix_fmt yuv420p -f null - 2>&1 | Out-String).Trim()
  $encoders.nvenc_works = ($LASTEXITCODE -eq 0)
  if (-not $encoders.nvenc_works) { $encoders.nvenc_message = ($msg -split "`n" | Select-Object -First 2) -join " " }
}
$whisperFilter = ($tools.ffmpeg.found -and ((& ffmpeg -hide_banner -filters 2>&1 | Out-String) -match "\bwhisper\b"))

# fonts: installed copies, or the copies bundled in assets/fonts
$repoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$fontKeys = @("HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts", "HKCU:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts")
$installedFonts = @()
foreach ($k in $fontKeys) { if (Test-Path $k) { $installedFonts += (Get-ItemProperty $k).PSObject.Properties.Name } }
$fonts = [ordered]@{
  inter_installed = [bool]($installedFonts -match "^Inter"); noto_sans_telugu_installed = [bool]($installedFonts -match "Noto Sans Telugu")
  bundled_inter = (Test-Path (Join-Path $repoRoot "assets\fonts\inter")); bundled_noto_sans_telugu = (Test-Path (Join-Path $repoRoot "assets\fonts\noto-sans-telugu"))
}

$hf = [ordered]@{ skill_installed = (Test-Path (Join-Path $env:USERPROFILE ".claude\skills\hyperframes")); node_ok = $false }
if ($tools.node.found -and $tools.node.version -match "v(\d+)") { $hf.node_ok = ([int]$Matches[1] -ge 22) }

# recommendation
$tier = "small"; $workers = 1
if ($ramTotal -gt 8 -and $ramTotal -le 16) { $tier = "medium"; $workers = 2 }
elseif ($ramTotal -gt 16) { $tier = "large"; $workers = 4 }
$notes = @()
$notes += "Render at 1920x1080, 30 fps, H.264. Run a 5 to 10 second benchmark before trying 4K or heavy effects."
if ($ramTotal -le 8) { $notes += "Low RAM: use 1 worker and low-memory mode, and close other applications before rendering." }
if ($ramFree -lt 1.5) { $notes += "Only $ramFree GB of RAM is free right now; close applications before rendering." }
if ($encoders.nvenc_works -eq $false) { $notes += "The hardware encoder failed its test ($($encoders.nvenc_message)). Use CPU (libx264) encoding and do not pass --gpu." }
elseif ($encoders.nvenc_works -eq $true) { $notes += "The hardware encoder passed its test. It is optional; compare quality with CPU encoding before using it." }
if (-not $browser.env_var_valid -and $browser.detected) { $notes += "Set HYPERFRAMES_BROWSER_PATH to $($browser.detected) so HyperFrames does not download its own browser." }
if (-not $browser.env_var_valid -and -not $browser.detected) { $notes += "No Chrome found. Ask before installing a browser; HyperFrames would otherwise download its own." }
if (-not $hf.node_ok) { $notes += "HyperFrames needs Node.js 22 or newer." }
if (-not $tools.ffmpeg.found -or -not $tools.ffprobe.found) { $notes += "FFmpeg and FFprobe are required. Ask before installing." }

$report = [ordered]@{
  generated = (Get-Date).ToString("s")
  os = "$($os.Caption) $($os.Version)"; cpu = $cpu.Name; logical_processors = $cpu.NumberOfLogicalProcessors
  ram_total_gb = $ramTotal; ram_free_gb = $ramFree; disk_free_gb = $diskFree
  gpus = $gpus; nvidia_smi = $nvidia; tools = $tools; browser = $browser; encoders = $encoders
  ffmpeg_whisper_filter = $whisperFilter; fonts = $fonts; hyperframes = $hf
  recommendation = [ordered]@{ tier = $tier; resolution = "1920x1080"; fps = 30; encoder = $(if ($encoders.nvenc_works -eq $true) { "libx264 (default) or h264_nvenc (optional)" } else { "libx264 (CPU)" }); workers = $workers; low_memory_mode = ($ramTotal -le 8); notes = $notes }
}
$json = $report | ConvertTo-Json -Depth 6
Set-Content -LiteralPath $OutFile -Value $json -Encoding UTF8

Write-Host "=== Faceless YouTube Studio: system audit ==="
Write-Host "OS: $($report.os)"; Write-Host "CPU: $($report.cpu) ($($report.logical_processors) logical processors)"
Write-Host "RAM: $ramTotal GB total, $ramFree GB free   Disk free: $diskFree GB"
foreach ($g in $gpus) { Write-Host "GPU: $($g.name)" }
foreach ($t in $tools.Keys) { $v = $tools[$t]; if ($v.found) { Write-Host ("{0,-8} {1}" -f $t, $v.version) } else { Write-Host ("{0,-8} MISSING" -f $t) } }
Write-Host "Browser: env var valid = $($browser.env_var_valid); detected = $($browser.detected)"
Write-Host "Encoders: libx264 $($encoders.libx264_listed); NVENC listed $($encoders.h264_nvenc_listed), works $($encoders.nvenc_works)"
Write-Host "Recommended tier: $tier, $workers worker(s), low-memory mode: $($ramTotal -le 8)"
foreach ($n in $notes) { Write-Host " - $n" }
Write-Host "Report written to $OutFile"
