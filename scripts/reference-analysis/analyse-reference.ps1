param([Parameter(Mandatory=$true)][string]$VideoPath,[string]$OutputDir=".\references\analysis")
$ErrorActionPreference="Stop"
if (!(Test-Path $VideoPath)) { throw "Video not found: $VideoPath" }
if (!(Get-Command ffprobe -ErrorAction SilentlyContinue)) { throw "ffprobe is required" }
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
$name=[IO.Path]::GetFileNameWithoutExtension($VideoPath)
ffprobe -v error -show_entries format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels -of json "$VideoPath" | Set-Content -Encoding UTF8 (Join-Path $OutputDir "$name-metadata.json")
ffmpeg -hide_banner -y -i "$VideoPath" -vf "fps=1/5,scale=480:-1" -q:v 3 (Join-Path $OutputDir "$name-frame-%04d.jpg")
Write-Host "Metadata and sample frames created. Full playback and timestamped review are still required."
