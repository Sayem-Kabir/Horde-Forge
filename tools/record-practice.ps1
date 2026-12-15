# Record only the selected BAND window. Stop with q in FFmpeg.
[CmdletBinding()]
param([int]$Seconds = 1800)
$ErrorActionPreference = 'Stop'
if ($Seconds -lt 1 -or $Seconds -gt 3600) { throw 'Duration outside 1–3600 seconds' }
$windows = @(Get-Process -Name band-desktop | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -eq 'Band' })
if ($windows.Count -ne 1) { throw 'Open the main BAND window before recording' }
$handle = $windows[0].MainWindowHandle
$dest = Join-Path $env:LOCALAPPDATA 'HordeForge\phase0\recordings'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
$file = Join-Path $dest ("practice-" + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + ".mkv")
Write-Output $file
$filter = "gfxcapture=hwnd=${handle}:max_framerate=15,hwdownload,format=bgra,scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p"
& ffmpeg -hide_banner -loglevel warning -n -filter_complex $filter -an -t $Seconds -fps_mode vfr -c:v libx264 -preset veryfast -crf 18 $file
if ($LASTEXITCODE) { throw 'Recording failed' }
& ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,nb_read_frames:format=duration $file
Get-FileHash -LiteralPath $file
