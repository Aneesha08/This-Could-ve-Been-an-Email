# Professor Demo Script

## 1. Opening

This project analyzes meetings as more than text. The core idea is that a transcript is a cognitive and social trace: it contains evidence about roles, hierarchy, participation, uncertainty, decisions, and follow-through.

The professor's feedback helped reshape the project from a simple action-item counter into a context-sensitive interpretation system.

## 2. Start the Demo

Run:

```powershell
.\run_demo.bat
```

Open:

```text
http://127.0.0.1:8765/
```

Keep the view set to `Demo`.

## 3. Show the Main Result

Use the default sample transcript and click `Analyze`.

Explain:

The PIS score is not only measuring positivity. It combines actions, decisions, blockers, filler, participation balance, and hierarchy pressure. The demo panel turns that into a readable interpretation: role hierarchy, collaboration pattern, and outcome realism.

## 4. Explain Role Hierarchy

Point to the `Role Hierarchy` card.

Say:

Speaker roles matter because an executive, manager, facilitator, expert, and observer should not be interpreted the same way. Agreement from a lower-power participant after a manager speaks may not mean the same thing as independent consensus. That is why the system includes hierarchy pressure and role-aware participation.

## 5. Compare Meeting Types

Click `Compare`.

Say:

The same conversational trace can mean different things depending on the meeting purpose. In a goal-oriented meeting, decisions and owners are productive. In an exploratory meeting, too many early decisions can be a premature closure signal. This is why the project has separate scoring models for goal-oriented and exploratory contexts.

Expected default comparison:

```text
Goal-oriented: 3.48
Exploratory: -4.39
```

## 6. Show PIS History

Click `Analyze` a few times or load both samples.

Say:

The history view addresses the comment about needing to see PIS over time. A single meeting verdict can be misleading, especially if the organization rewards socially acceptable but inefficient meetings. By saving PIS history and adding human outcome labels such as completed, no change, or reopened, the system can compare AI verdicts against realistic outcomes.

## 7. Show Audio Path

Choose `sample_meeting_audio.mp3` and click `Transcribe Audio`.

Say:

The audio path uses Whisper when available. This sample verifies the end-to-end pipeline: audio to transcript to PIS report. The current audio demo does not include diarization, so it is best for testing transcription and scoring. The speaker-labeled transcript demo is better for showing role hierarchy.

## 8. Closing

The contribution is not just NLP extraction. The project demonstrates non-trivial perceptual-cognitive interpretation of meeting traces across different social work contexts. It asks whether a meeting produced realistic collaborative progress or merely a socially acceptable record of activity.

## 9. Optional Technical View

Switch to `Technical`.

Say:

The technical view exposes the speaker table, scoring components, raw JSON, and history export. This is useful for debugging, calibration, and future model evaluation.
