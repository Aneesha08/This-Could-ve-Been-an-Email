# Long Audio Notes

Whisper can process long meetings, but a 45-minute file may take a long time on CPU. In the browser, it can look like the app is frozen while the Python server is still working.

The app now automatically splits long uploads into 10-minute chunks before transcription. This makes large files more reliable, but it does not make CPU transcription instant.

## Recommended Workflow

For demos and testing, split long audio into 5-10 minute chunks:

```powershell
.\split_audio_for_demo.ps1 -InputAudio "C:\path\to\meeting.mp3" -Minutes 10
```

Then upload one file from:

```text
audio_chunks
```

at a time.

## Why Split?

- Short clips transcribe faster.
- Browser uploads are less likely to appear stuck.
- You can test whether a specific section contains decisions, blockers, or action items.
- A live class demo is safer with a short clip.

## Full Meeting Option

You can still run a full 45-minute file from PowerShell:

```powershell
python meeting_productivity_analyzer.py --audio "C:\path\to\meeting.mp3" --meeting-type goal-oriented --meeting-id full-meeting --out full_meeting_report.json
```

Expect this to take several minutes or longer on CPU. Keep the PowerShell window open until it finishes.

## Speed Settings

The default model is:

```text
tiny
```

You can change chunk length:

```powershell
$env:MEETING_AUDIO_CHUNK_MINUTES="5"
python meeting_server.py
```

You can use a different Whisper model, but larger models are slower:

```powershell
$env:MEETING_WHISPER_MODEL="base"
python meeting_server.py
```
