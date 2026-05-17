$ErrorActionPreference = "Stop"

$workspace = Split-Path -Parent $MyInvocation.MyCommand.Path
$outDir = Join-Path $workspace "test_audio"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$edge = Get-Command edge-tts -ErrorAction SilentlyContinue
if (-not $edge) {
  Write-Error "edge-tts is not installed. Install it with: pip install edge-tts"
}

$samples = @(
  @{
    Name = "goal_status_meeting"
    Text = @"
Speaker A. Let us confirm the release plan and blockers.
Speaker B. I will finish the final QA checklist by Thursday.
Speaker C. The only blocker is the payment test environment.
Speaker A. Good. Who owns that follow up?
Speaker C. I will contact the platform team today and confirm by tomorrow.
Speaker B. Decision confirmed. We release after payment testing passes.
"@
  },
  @{
    Name = "exploratory_brainstorm"
    Text = @"
Speaker A. Today is exploratory. We are not deciding yet.
Speaker B. What problem are users actually trying to solve?
Speaker C. Maybe the meeting issue is not time, but unclear ownership.
Speaker D. What evidence would show that a meeting created real progress?
Speaker A. Good question. Let us compare several scoring models before choosing one.
Speaker C. We should also ask whether hierarchy changes how agreement appears in the transcript.
"@
  },
  @{
    Name = "make_work_risk"
    Text = @"
Speaker A. Thanks everyone. This was a very positive discussion.
Speaker B. Yes, I agree. The direction sounds good.
Speaker C. I also agree. Everything seems fine.
Speaker A. Great. I think we are aligned.
Speaker B. Yes, very aligned.
Speaker C. Sounds good to me.
Speaker A. Perfect. We can meet again next week and continue the conversation.
"@
  },
  @{
    Name = "hierarchy_pressure"
    Text = @"
Speaker A. As the manager, I think we should launch this Friday.
Speaker B. I guess that sounds okay.
Speaker C. I have a concern about the analytics dashboard, but maybe it is fine.
Speaker A. Good. Then we are agreed.
Speaker D. Yes, agreed.
Speaker B. I will try to make the support notes work by Friday.
Speaker C. I still think there is some risk, but we can move forward.
"@
  }
)

foreach ($sample in $samples) {
  $path = Join-Path $outDir "$($sample.Name).mp3"
  Write-Host "Generating $path"
  & edge-tts --voice "en-US-AriaNeural" --text $sample.Text --write-media $path
}

Write-Host ""
Write-Host "Created test audio files in $outDir"
