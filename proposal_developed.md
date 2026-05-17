# AI Meeting Productivity Analyzer: Developed Project Proposal

## Project Goal

This project will analyze meeting audio or transcripts to estimate whether a meeting produced real collaborative value or mainly socially acceptable "make-work." The system will generate a speaker-labeled transcript, model each speaker's role in the meeting hierarchy, classify the meeting context, compute a Productivity Impact Score (PIS), and track PIS history against realistic outcomes.

The professor's comments shift the project from a simple transcript scoring tool into a cognitive trace interpretation problem: the transcript is treated as evidence of attention, power, decision-making, coordination, and exploration.

## Core Research Question

Can conversational transcripts reveal patterns of effective collaboration versus performative or inefficient collaboration across different types of social work contexts?

Subquestions:

1. How do hierarchical roles affect the interpretation of agreement, silence, interruptions, and decisions?
2. How should productivity scoring differ between goal-oriented meetings and exploratory meetings?
3. Can PIS history predict realistic outcomes better than socially acceptable meeting verdicts?
4. Which NLP signals are reliable enough for a first-pass prototype, and which require human review?

## Speaker Role Model

The system will assign or infer roles for each speaker. Roles are not just labels; they change how utterances are interpreted.

| Role | Expected Contribution | Transcript Interpretation |
| --- | --- | --- |
| Executive / sponsor | Sets strategic constraints, approves direction | Agreement from others may reflect hierarchy pressure, not true consensus |
| Manager / lead | Coordinates work and assigns ownership | Action items from this speaker matter only if accepted by an owner |
| Facilitator | Manages turn-taking and agenda | Questions and summaries are productive even if they are not decisions |
| Domain expert | Adds evidence and risk assessment | Technical objections should reduce false confidence in a positive verdict |
| Client / stakeholder | Defines needs and validates outcomes | Questions and objections may be more important than talk time volume |
| Participant / contributor | Executes or contributes ideas | Silence may indicate exclusion, lack of relevance, or hierarchy pressure |
| Observer | Low expected contribution | Low talk time should not be penalized heavily |

The analyzer will support a role file such as:

```json
{
  "Speaker A": "facilitator",
  "Speaker B": "manager",
  "Speaker C": "expert",
  "Speaker D": "participant"
}
```

## Meeting Context Model

The same transcript signal can mean different things depending on meeting type.

### Goal-Oriented Meetings

Goal-oriented meetings should produce decisions, owners, deadlines, risk clarification, and next steps. The PIS score should reward action density and decision density, while penalizing unresolved blockers, filler, circular talk, and hierarchy pressure.

Examples:

- Sprint planning
- Incident review
- Client status meeting
- Project decision meeting

### Exploratory Meetings

Exploratory meetings should produce useful questions, alternatives, shared understanding, uncertainty reduction, and idea diversity. They should not be penalized simply because they have fewer action items.

Examples:

- Brainstorming
- Research discussion
- Early design meeting
- Discovery interview

In exploratory meetings, too many early decisions can be a warning sign because the group may be prematurely closing the problem space.

## Effective Collaboration vs. Make-Work

The project will distinguish between surface-level productivity and realistic productivity.

Effective collaboration indicators:

- Clear decisions with reasons
- Action items with owners and deadlines
- Balanced participation relative to role expectations
- Constructive disagreement
- Blockers surfaced early
- Questions that reduce uncertainty
- Follow-up outcomes that match meeting claims

Make-work indicators:

- Positive sentiment but no decisions or owned actions
- Repeated agreement without evidence or clarification
- High-status speaker dominates while others simply affirm
- Many updates but no change in project state
- Long duration with low decision/action density
- Socially acceptable ending that hides unresolved disagreement

This directly addresses the concern that companies often reward meetings that feel professional or agreeable even when they are inefficient.

## Revised PIS Design

The Productivity Impact Score should not be a single universal formula. It should be context-sensitive:

### Goal-Oriented PIS

```text
PIS = sentiment
    + action density
    + decision density
    + participation balance
    - blocker density
    - filler ratio
    - hierarchy pressure
```

### Exploratory PIS

```text
PIS = sentiment
    + useful question density
    + participation balance
    - premature decision penalty
    - blocker density
    - filler ratio
    - hierarchy pressure
```

The score should be interpreted with a realism flag:

- `plausible`: transcript contains concrete signals supporting the verdict
- `hierarchy_pressure_risk`: agreement may be shaped by role power
- `socially_acceptable_make_work_risk`: meeting sounds positive but lacks concrete outputs

## PIS History and Outcome Tracking

The project will store historical PIS results in a CSV file. Over multiple meetings, the system can compare:

- PIS score
- meeting type
- meeting verdict
- number of action items
- number of decisions
- realism flag
- eventual human-labeled outcome

This is important because a single meeting score may be misleading. The history allows evaluation of whether high PIS meetings actually lead to realistic outcomes.

Suggested outcome labels:

- `completed`: action items were completed
- `partially_completed`: some follow-up happened
- `no_change`: meeting did not change work state
- `reopened`: decision had to be revisited
- `unknown`: no outcome data yet

## Technical Pipeline

1. Input audio/video or transcript
2. Transcription using Whisper or wav2vec 2.0
3. Speaker diarization using pyannote.audio or ECAPA-TDNN embeddings
4. Speaker-role mapping using a manual role JSON file for the prototype
5. Transcript parsing into speaker turns
6. NLP feature extraction:
   - actions
   - blockers
   - decisions
   - questions
   - sentiment
   - filler ratio
   - talk-time balance
   - interruption or overlap risk
7. Context-sensitive PIS scoring
8. Realism classification
9. Historical PIS tracking
10. JSON/CSV report generation

## Prototype Scope

The included prototype works immediately on speaker-labeled transcripts and supports optional audio transcription if Whisper is installed. This makes the project testable now while leaving room for deeper audio models later.

Run on a transcript:

```bash
python meeting_productivity_analyzer.py --transcript sample_transcript_goal.txt --roles sample_roles.json --meeting-type goal-oriented --history pis_history.csv --out report_goal.json
```

Run on another meeting type:

```bash
python meeting_productivity_analyzer.py --transcript sample_transcript_exploratory.txt --roles sample_roles.json --meeting-type exploratory --history pis_history.csv --out report_exploratory.json
```

Run on audio after installing Whisper:

```bash
python meeting_productivity_analyzer.py --audio meeting.wav --meeting-type goal-oriented --history pis_history.csv --out report_audio.json
```

For role-sensitive analysis, audio should eventually be diarized so the transcript contains speaker labels.

## Evaluation Plan

1. Collect 6-10 meeting samples across goal-oriented and exploratory contexts.
2. Produce transcripts with speaker labels.
3. Manually label speaker roles.
4. Run the analyzer and record PIS history.
5. Human-code each meeting outcome after follow-up:
   - Were actions completed?
   - Were decisions realistic?
   - Did the meeting need to be repeated?
   - Did participants only produce socially acceptable agreement?
6. Compare PIS and realism flags against human-coded outcomes.
7. Revise feature weights and role rules based on mismatches.

## Expected Contribution

The project demonstrates that meeting productivity analysis is not only an NLP extraction task. It is a perceptual-cognitive interpretation task where role hierarchy, meeting purpose, social norms, and historical outcomes affect what transcript signals actually mean.

