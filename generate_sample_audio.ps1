$ErrorActionPreference = "Stop"

$workspace = Split-Path -Parent $MyInvocation.MyCommand.Path
$mp3Out = Join-Path $workspace "sample_meeting_audio.mp3"
$wavOut = Join-Path $workspace "sample_meeting_audio.wav"
$text = @"
Speaker A. Let us use this meeting to confirm the launch plan and identify any blockers.
Speaker B. I agree. We need to finalize the customer email by Friday and I will own that.
Speaker C. The only issue is that the analytics dashboard is still unclear and may delay reporting.
Speaker A. Good. What action would resolve that blocker?
Speaker C. I can follow up with data engineering today and confirm the dashboard status by Monday.
Speaker D. I will update the support notes after the email is approved.
Speaker B. Decision confirmed. We will launch after analytics validation.
"@

$edge = Get-Command edge-tts -ErrorAction SilentlyContinue
if ($edge) {
  & edge-tts --voice "en-US-AriaNeural" --text $text --write-media $mp3Out
  Write-Host "Created $mp3Out"
  exit 0
}

try {
  Add-Type -AssemblyName System.Speech
  $voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $voice.Rate = -1
  $voice.Volume = 100
  $voice.SetOutputToWaveFile($wavOut)
  $voice.Speak($text)
  $voice.Dispose()
  Write-Host "Created $wavOut"
} catch {
  Write-Error "No TTS engine is available. Install edge-tts with: pip install edge-tts"
}
