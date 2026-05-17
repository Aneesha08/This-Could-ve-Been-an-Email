# Test Audio Notes

Generate the files with:

```powershell
.\generate_more_test_audio.ps1
```

The generated files are saved in:

```text
test_audio
```

## Files

### `goal_status_meeting.mp3`

Use with `Goal` mode.

Expected behavior:

- Better score in Goal mode than Explore mode
- Contains owners, blockers, follow-up, and a decision

### `exploratory_brainstorm.mp3`

Use with `Explore` mode.

Expected behavior:

- Better suited to Explore mode
- Contains questions, uncertainty, alternative scoring models, and role-awareness discussion

### `make_work_risk.mp3`

Use to show socially acceptable but weak collaboration.

Expected behavior:

- Positive tone
- Few or no concrete decisions/action owners
- Useful for explaining make-work risk

### `hierarchy_pressure.mp3`

Use to explain hierarchy and agreement.

Expected behavior:

- Shows manager influence
- Includes hesitation and risk concerns
- Useful for explaining why agreement is not always real consensus

## Demo Tip

For the cleanest professor demo, upload one file, click `Transcribe Audio`, then click `Compare`.

Short files are much safer than a long recording during a live presentation.
