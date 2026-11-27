$ErrorActionPreference = "Continue"
Write-Host "=== Faceless YouTube Studio | Windows preflight ==="
$os = Get-CimInstance Win32_OperatingSystem
$cs = Get-CimInstance Win32_ComputerSystem
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
Write-Host "OS: $($os.Caption) $($os.Version)"
Write-Host "CPU: $($cpu.Name)"
Write-Host "LogicalProcessors: $($cpu.NumberOfLogicalProcessors)"
Write-Host "RAM_GB: $([math]::Round($cs.TotalPhysicalMemory / 1GB, 1))"
$driveLetter = (Get-Location).Drive.Name
if ($driveLetter) { $disk = Get-PSDrive -Name $driveLetter; Write-Host "FreeDisk_GB: $([math]::Round($disk.Free / 1GB, 1))" }
Write-Host "`n--- GPU ---"
Get-CimInstance Win32_VideoController | ForEach-Object {
  $vram = if ($_.AdapterRAM) { [math]::Round($_.AdapterRAM / 1GB,1) } else { "unknown" }
  Write-Host "GPU: $($_.Name) | VRAM_GB: $vram | Driver: $($_.DriverVersion)"
}
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) { nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader }
Write-Host "`n--- Tools ---"
foreach ($cmd in @("git","node","npm","python","ffmpeg","ffprobe","claude")) {
  $found = Get-Command $cmd -ErrorAction SilentlyContinue
  if ($found) { Write-Host "$cmd : $($found.Source)"; if ($cmd -eq "node") { node --version }; if ($cmd -eq "python") { python --version }; if ($cmd -eq "ffmpeg") { ffmpeg -version | Select-Object -First 1 } }
  else { Write-Host "$cmd : MISSING" }
}
Write-Host "Report stays local. Run a 5-10 second render benchmark before 4K/heavy effects."
