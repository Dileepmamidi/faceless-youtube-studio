<#
.SYNOPSIS
  Prepare the two stock-footage clips used by the sample projects from the original Pexels downloads.
.DESCRIPTION
  Nothing is downloaded. You download the two original files yourself from their Pexels pages (links in README.md,
  Pexels licence), then run this script. It checks the originals against the recorded SHA-256 hashes, then cuts and
  converts them to 1920x1080 at 30 fps, H.264, without audio. The prepared clips are not committed to the repository.
.PARAMETER A1  Path to the original A1 file (2560x1440, about 41.7 MiB).
.PARAMETER A2  Path to the original A2 file (2560x1440, about 146.1 MiB).
.PARAMETER OutDir  Where to write clip-a-a2.mp4 and clip-b-a1.mp4 (default: this folder).
#>
param([Parameter(Mandatory = $true)][string]$A1, [Parameter(Mandatory = $true)][string]$A2, [string]$OutDir = $PSScriptRoot)
$ErrorActionPreference = "Stop"
$expected = @{ A1 = "591001E22C17098668D47B339FC716C43D3D0A9C6B2A4E26DB1B38A1AA6CBB5D"; A2 = "510CA6220379CD80B2A5B48BEDD70D44222206FFBF066C00C61FB578E75E3534" }
foreach ($k in @("A1", "A2")) {
  $p = Get-Variable $k -ValueOnly
  if (-not (Test-Path -LiteralPath $p)) { throw "$k not found: $p" }
  $h = (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash
  if ($h -ne $expected[$k]) { Write-Warning "$k hash differs from the recorded original ($h). Pexels may have re-encoded the file; check the clip by eye." }
}
New-Item -ItemType Directory -Force $OutDir | Out-Null
$vf = "scale=1920:1080:flags=lanczos:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,format=yuv420p"
$jobs = @(
  @{ name = "clip-a-a2.mp4"; src = $A2; ss = 32; frames = 144 },   # A2 from 32.000 s, 4.8 s
  @{ name = "clip-b-a1.mp4"; src = $A1; ss = 0;  frames = 336 }    # A1 from 0.000 s, 11.2 s
)
foreach ($j in $jobs) {
  $out = Join-Path $OutDir $j.name
  if (Test-Path -LiteralPath $out) { Write-Host "exists, skipped: $out"; continue }
  & ffmpeg -hide_banner -loglevel error -n -ss $j.ss -i $j.src -an -sn -dn -map 0:v:0 -vf $vf -frames:v $j.frames `
    -c:v libx264 -preset slow -crf 18 -profile:v high -g 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv `
    -movflags +faststart -map_metadata -1 $out
  if ($LASTEXITCODE -ne 0) { throw "ffmpeg failed for $($j.name)" }
  Write-Host "wrote $out"
}
