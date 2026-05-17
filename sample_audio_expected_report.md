# Sample Audio Expected Report

## File

`sample_meeting_audio.mp3`

Generate it with:

```powershell
.\generate_sample_audio.ps1
```

## Demo Expectation

This synthetic audio reads the same goal-oriented meeting used in `sample_transcript_goal.txt`. Because the audio is produced by text-to-speech and Whisper may omit literal speaker labels, exact speaker diarization is not expected from this sample. The purpose of the file is to verify that the audio upload path works end-to-end:

1. Upload audio.
2. Whisper transcribes it.
3. The transcript is inserted into the transcript box.
4. The Python analyzer returns a PIS report.

For a controlled scoring demo, use `sample_transcript_goal.txt` with `sample_roles.json`. Its expected Python-backed report is:

```text
PIS: 3.48
Verdict: Moderately productive
Meeting type: goal-oriented
Actions: 8
Decisions: 4
Blockers: 2
Questions: 1
Outcome realism: plausible
```

For the generated audio file itself, the verified Whisper-backed report on this machine was:

```text
PIS: 4.45
Verdict: Moderately productive
Meeting type: goal-oriented
Speakers: 1
Actions: 8
Decisions: 4
Blockers: 2
Questions: 1
Outcome realism: plausible
```

The score differs from the controlled transcript score because the simple audio path does not perform diarization; it labels the transcription as `Speaker 1`, so participation balance becomes perfect rather than role-distributed.

## Interpretation

The sample is productive under the goal-oriented model because it contains owned follow-ups, decisions, and blocker resolution. The same transcript scores lower under the exploratory model because it closes the conversation quickly rather than expanding alternatives.
