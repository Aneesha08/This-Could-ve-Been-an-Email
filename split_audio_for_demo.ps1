$ErrorActionPreference = "Stop"

param(
  [Parameter(Mandatory = $true)]
  [string]$InputAudio,

  [int]$Minutes = 10
)

$workspace = Split-Path -Parent $MyInvocation.MyCommand.Path
$inputPath = Resolve-Path $InputAudio
$chunkDir = Join-Path $workspace "audio_chunks"
$ffmpeg = Join-Path $workspace ".ffmpeg\ffmpeg.exe"

if (-not (Test-Path $ffmpeg)) {
  Write-Error "ffmpeg helper not found at $ffmpeg. Run one audio transcription first or install imageio-ffmpeg."
}

New-Item -ItemType Directory -Force -Path $chunkDir | Out-Null

$baseName = [System.IO.Path]::GetFileNameWithoutExtension($inputPath.Path)
$segmentSeconds = $Minutes * 60
$outputPattern = Join-Path $chunkDir "$baseName`_part_%03d.mp3"

& $ffmpeg -y -i $inputPath.Path -vn -ar 16000 -ac 1 -b:a 64k -f segment -segment_time $segmentSeconds $outputPattern

Write-Host "Created chunks in $chunkDir"
Write-Host "Upload one chunk at a time in the web app, or transcribe from PowerShell."
