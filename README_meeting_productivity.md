# Meeting Productivity Analyzer

This prototype expands the AI Meeting Productivity proposal into a testable project. It analyzes speaker-labeled meeting transcripts, models hierarchical roles, scores meetings differently for goal-oriented versus exploratory contexts, and stores PIS history.

## Quick Start

Open the browser interface:

```text
meeting_analyzer.html
```

The web version analyzes pasted or uploaded speaker-labeled transcripts and lets you download the JSON report. Direct audio transcription still belongs to the Python/Whisper path.

Browser runs are saved in local PIS history using `localStorage`. The history panel shows run count, average PIS, best PIS, recent meeting verdicts, and an exportable CSV.

The comparison panel scores the same transcript as both `goal-oriented` and `exploratory`. This is useful for demonstrating the professor's point that the same conversational trace can mean different things depending on meeting purpose.

Use the `Demo` view for a professor-facing presentation: it hides raw JSON and emphasizes the research argument, role hierarchy, collaboration pattern, realism flag, and meeting-type comparison. Use `Technical` view when you want the full speaker table and raw report JSON.

For the full web demo backed by the same Python scoring engine as the CLI, run:

```powershell
python meeting_server.py
```

Then open:

```text
http://127.0.0.1:8765/
```

When opened this way, the browser sends transcript text and role JSON to `/api/analyze`, which calls `meeting_productivity_analyzer.py`. If you open `meeting_analyzer.html` directly from the filesystem, the page falls back to its built-in browser scoring.

On Windows you can also double-click:

```text
run_demo.bat
```

The demo view includes an `Export Demo PDF` button. It uses the browser print dialog, so choose `Save as PDF` as the destination.

Audio upload is available from the web UI when running through `meeting_server.py`. Choose an audio/video file, then click `Transcribe Audio`. This requires the optional `openai-whisper` package and its audio dependencies. If Whisper is not installed, the app will show a clear error and you can still analyze pasted transcripts.

Audio demo dependencies can be installed with:

```powershell
pip install -r requirements-audio.txt
```

Generate the sample audio with:

```powershell
.\generate_sample_audio.ps1
```

The generated audio report expectation is documented in `sample_audio_expected_report.md`, and a presentation walkthrough is available in `professor_demo_script.md`.

For long meetings such as 45-minute recordings, split the file first:

```powershell
.\split_audio_for_demo.ps1 -InputAudio "C:\path\to\meeting.mp3" -Minutes 10
```

Then upload one chunk at a time. See `long_audio_notes.md`.

The server also auto-splits long uploads into 10-minute chunks and uses Whisper `tiny` by default for faster testing.

```powershell
python meeting_productivity_analyzer.py --transcript sample_transcript_goal.txt --roles sample_roles.json --meeting-type goal-oriented --history pis_history.csv --out report_goal.json
```

```powershell
python meeting_productivity_analyzer.py --transcript sample_transcript_exploratory.txt --roles sample_roles.json --meeting-type exploratory --history pis_history.csv --out report_exploratory.json
```

## Transcript Format

Use either simple speaker labels:

```text
Speaker A: We need to finalize this by Friday.
Speaker B: I will own the follow-up.
```

or timestamped speaker labels:

```text
[0.0-3.2] Speaker A: We need to finalize this by Friday.
[3.3-6.0] Speaker B: I will own the follow-up.
```

Timestamps make talk-time and interruption estimates stronger. Without timestamps, talk time is estimated from word count.

## Testing Different Audio

The current code can accept audio with `--audio`, but it requires the optional `openai-whisper` package to be installed locally. For the strongest version of the project, use diarization first so the transcript has separate speakers.

Recommended testing workflow:

1. Convert or record meeting audio.
2. Transcribe it with Whisper, Zoom transcript export, Otter, or another tool.
3. Add speaker labels if needed.
4. Create a role JSON file.
5. Run this analyzer with the right meeting type.
6. Compare the report against the actual meeting outcome later.

## Why This Addresses the Professor's Comments

The developed proposal now explains that the project is not just counting action items. It treats transcripts as cognitive and social traces. Role hierarchy changes how agreement, silence, and interruptions are interpreted. Goal-oriented meetings and exploratory meetings use different PIS formulas. PIS history is stored so verdicts can be compared to realistic outcomes instead of socially acceptable meeting endings.
