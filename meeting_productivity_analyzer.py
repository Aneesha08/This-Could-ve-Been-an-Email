#!/usr/bin/env python3
"""
Meeting Productivity Analyzer prototype.

This version is intentionally dependency-light so it can analyze speaker-labeled
transcripts immediately. If OpenAI Whisper is installed locally, it can also
transcribe audio before analysis, but speaker role analysis works best when the
input transcript includes speaker labels.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


POSITIVE_WORDS = {
    "agree", "clear", "confirmed", "good", "great", "helpful", "progress",
    "resolved", "support", "thanks", "useful", "valuable", "yes",
}
NEGATIVE_WORDS = {
    "blocked", "confused", "delay", "difficult", "issue", "problem",
    "stuck", "unclear", "waste", "wrong",
}
FILLERS = {"um", "uh", "like", "you know", "sort of", "kind of", "basically"}
ACTION_PATTERNS = [
    re.compile(r"\b(i|we|you|they)\s+(will|can|should|need to|have to|plan to)\b", re.I),
    re.compile(r"\b(action item|todo|follow up|take ownership|owner|deadline|by friday|by monday)\b", re.I),
]
BLOCKER_PATTERNS = [
    re.compile(r"\b(blocked|stuck|unclear|confused|risk|issue|dependency|waiting on)\b", re.I),
]
DECISION_PATTERNS = [
    re.compile(r"\b(decided|decision|agreed|approved|confirmed|finalize|we will go with)\b", re.I),
]

ROLE_POWER = {
    "executive": 5,
    "manager": 4,
    "facilitator": 3,
    "client": 3,
    "expert": 3,
    "participant": 2,
    "observer": 1,
    "unknown": 2,
}


@dataclass
class Turn:
    speaker: str
    text: str
    start_seconds: float | None = None
    end_seconds: float | None = None


@dataclass
class SpeakerStats:
    role: str
    word_count: int
    turn_count: int
    talk_seconds: float
    sentiment: float
    questions: int
    actions: int
    blockers: int
    decisions: int
    filler_ratio: float
    interruption_risk: float


def parse_timestamp(value: str) -> float:
    value = value.strip()
    parts = value.split(":")
    if len(parts) == 1:
        return float(parts[0])
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])


def parse_transcript(text: str) -> list[Turn]:
    turns: list[Turn] = []
    current_speaker: str | None = None
    current_text: list[str] = []

    timed_pattern = re.compile(
        r"^\s*\[?(\d{1,2}:\d{2}(?::\d{2})?|\d+(?:\.\d+)?)\s*[-\u2013]\s*"
        r"(\d{1,2}:\d{2}(?::\d{2})?|\d+(?:\.\d+)?)\]?\s*([^:]+):\s*(.+)$"
    )
    simple_pattern = re.compile(r"^\s*([^:\n]{1,60}):\s*(.+)$")

    def flush() -> None:
        nonlocal current_speaker, current_text
        if current_speaker and current_text:
            turns.append(Turn(current_speaker.strip(), " ".join(current_text).strip()))
        current_speaker = None
        current_text = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        timed = timed_pattern.match(line)
        if timed:
            flush()
            start, end, speaker, utterance = timed.groups()
            turns.append(Turn(speaker.strip(), utterance.strip(), parse_timestamp(start), parse_timestamp(end)))
            continue
        simple = simple_pattern.match(line)
        if simple:
            flush()
            current_speaker, utterance = simple.groups()
            current_text.append(utterance)
        elif current_speaker:
            current_text.append(line)
    flush()
    return turns


def load_roles(path: Path | None) -> dict[str, str]:
    if not path:
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {str(k): str(v).lower() for k, v in data.items()}


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z']+", text.lower())


def count_patterns(patterns: Iterable[re.Pattern[str]], text: str) -> int:
    return sum(len(pattern.findall(text)) for pattern in patterns)


def sentiment_score(words: list[str]) -> float:
    if not words:
        return 0.0
    counts = Counter(words)
    pos = sum(counts[word] for word in POSITIVE_WORDS)
    neg = sum(counts[word] for word in NEGATIVE_WORDS)
    return max(-1.0, min(1.0, (pos - neg) / math.sqrt(len(words))))


def estimate_interruptions(turns: list[Turn], roles: dict[str, str]) -> dict[str, float]:
    risks: dict[str, float] = defaultdict(float)
    for previous, current in zip(turns, turns[1:]):
        if previous.end_seconds is None or current.start_seconds is None:
            continue
        overlap = previous.end_seconds - current.start_seconds
        if overlap > 0:
            role = roles.get(current.speaker, "unknown")
            power_weight = ROLE_POWER.get(role, ROLE_POWER["unknown"])
            risks[current.speaker] += min(overlap, 5.0) * power_weight
    return risks


def analyze_turns(turns: list[Turn], roles: dict[str, str]) -> tuple[dict[str, SpeakerStats], dict[str, float]]:
    by_speaker: dict[str, list[Turn]] = defaultdict(list)
    for turn in turns:
        by_speaker[turn.speaker].append(turn)

    interruption_risks = estimate_interruptions(turns, roles)
    stats: dict[str, SpeakerStats] = {}
    all_talk_seconds = []

    for speaker, speaker_turns in by_speaker.items():
        full_text = " ".join(turn.text for turn in speaker_turns)
        words = tokenize(full_text)
        timed_seconds = [
            max(0.0, (turn.end_seconds or 0.0) - (turn.start_seconds or 0.0))
            for turn in speaker_turns
            if turn.start_seconds is not None and turn.end_seconds is not None
        ]
        talk_seconds = sum(timed_seconds) if timed_seconds else len(words) / 2.5
        all_talk_seconds.append(talk_seconds)
        filler_hits = sum(full_text.lower().count(filler) for filler in FILLERS)
        stats[speaker] = SpeakerStats(
            role=roles.get(speaker, "unknown"),
            word_count=len(words),
            turn_count=len(speaker_turns),
            talk_seconds=round(talk_seconds, 2),
            sentiment=round(sentiment_score(words), 3),
            questions=full_text.count("?"),
            actions=count_patterns(ACTION_PATTERNS, full_text),
            blockers=count_patterns(BLOCKER_PATTERNS, full_text),
            decisions=count_patterns(DECISION_PATTERNS, full_text),
            filler_ratio=round(filler_hits / max(len(words), 1), 4),
            interruption_risk=round(interruption_risks.get(speaker, 0.0), 2),
        )

    total_talk = sum(all_talk_seconds)
    if not all_talk_seconds or max(all_talk_seconds) == 0:
        participation_balance = 0.0
    else:
        participation_balance = min(all_talk_seconds) / max(all_talk_seconds)

    meeting_metrics = {
        "speaker_count": len(by_speaker),
        "duration_minutes_estimate": round(total_talk / 60, 2),
        "participation_balance": round(participation_balance, 3),
        "total_actions": sum(s.actions for s in stats.values()),
        "total_blockers": sum(s.blockers for s in stats.values()),
        "total_decisions": sum(s.decisions for s in stats.values()),
        "total_questions": sum(s.questions for s in stats.values()),
        "avg_sentiment": round(sum(s.sentiment for s in stats.values()) / max(len(stats), 1), 3),
        "avg_filler_ratio": round(sum(s.filler_ratio for s in stats.values()) / max(len(stats), 1), 4),
        "hierarchy_pressure": round(sum(s.interruption_risk for s in stats.values()) / max(total_talk, 1), 3),
    }
    return stats, meeting_metrics


def score_pis(metrics: dict[str, float], meeting_type: str) -> tuple[float, str, dict[str, float]]:
    minutes = max(metrics["duration_minutes_estimate"], 1.0)
    action_density = metrics["total_actions"] / minutes
    blocker_density = metrics["total_blockers"] / minutes
    decision_density = metrics["total_decisions"] / minutes
    question_density = metrics["total_questions"] / minutes

    if meeting_type == "exploratory":
        components = {
            "sentiment": metrics["avg_sentiment"] * 2.0,
            "useful_questions": min(question_density, 1.2) * 2.5,
            "participation_balance": metrics["participation_balance"] * 2.0,
            "premature_decision_penalty": -max(0.0, decision_density - 0.4) * 1.5,
            "blocker_penalty": -blocker_density * 1.2,
            "filler_penalty": -metrics["avg_filler_ratio"] * 5.0,
            "hierarchy_penalty": -metrics["hierarchy_pressure"] * 4.0,
        }
    else:
        components = {
            "sentiment": metrics["avg_sentiment"] * 2.0,
            "action_density": min(action_density, 1.5) * 2.5,
            "decision_density": min(decision_density, 1.0) * 2.0,
            "participation_balance": metrics["participation_balance"] * 1.5,
            "blocker_penalty": -blocker_density * 1.5,
            "filler_penalty": -metrics["avg_filler_ratio"] * 5.0,
            "hierarchy_penalty": -metrics["hierarchy_pressure"] * 4.0,
        }

    score = max(-10.0, min(10.0, sum(components.values())))
    if score >= 6:
        verdict = "Highly productive"
    elif score >= 2:
        verdict = "Moderately productive"
    elif score >= -2:
        verdict = "Low productivity / ambiguous"
    else:
        verdict = "Unproductive"
    return round(score, 2), verdict, {k: round(v, 3) for k, v in components.items()}


def outcome_realism(report: dict) -> dict[str, str]:
    metrics = report["meeting_metrics"]
    score = report["pis_score"]
    if score >= 4 and metrics["total_actions"] == 0 and metrics["total_decisions"] == 0:
        return {
            "status": "socially_acceptable_make_work_risk",
            "reason": "Positive tone without decisions or owned actions can look successful while creating little operational value.",
        }
    if metrics["hierarchy_pressure"] > 0.08:
        return {
            "status": "hierarchy_pressure_risk",
            "reason": "High-power speakers may be shaping the transcript, so agreement should not be treated as reliable consensus.",
        }
    return {
        "status": "plausible",
        "reason": "The transcript contains enough concrete exchange signals for the verdict to be treated as a realistic first-pass estimate.",
    }


def transcribe_audio(audio_path: Path) -> str:
    ffmpeg_path = ensure_ffmpeg_available()
    try:
        import whisper  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Audio transcription needs the optional 'openai-whisper' package. "
            "Install it, or provide a speaker-labeled transcript with --transcript."
        ) from exc
    model_name = os.environ.get("MEETING_WHISPER_MODEL", "tiny")
    model = whisper.load_model(model_name)
    chunk_minutes = int(os.environ.get("MEETING_AUDIO_CHUNK_MINUTES", "10"))
    chunk_paths = split_audio_if_long(audio_path, ffmpeg_path, chunk_minutes)
    if len(chunk_paths) > 1:
        transcripts = []
        try:
            for index, chunk_path in enumerate(chunk_paths, 1):
                transcripts.append(transcribe_audio_file(model, chunk_path, speaker=f"Speaker {index}"))
        finally:
            for chunk_path in chunk_paths:
                chunk_path.unlink(missing_ok=True)
        return "\n".join(transcripts)
    return transcribe_audio_file(model, audio_path, speaker="Speaker 1")


def transcribe_audio_file(model: object, audio_path: Path, speaker: str = "Speaker 1") -> str:
    result = model.transcribe(
        str(audio_path),
        language=os.environ.get("MEETING_WHISPER_LANGUAGE", "en"),
        fp16=False,
        condition_on_previous_text=False,
    )
    segments = result.get("segments") or []
    if not segments:
        return f"{speaker}: {result.get('text', '').strip()}"
    lines = []
    for segment in segments:
        start = round(float(segment.get("start", 0)), 2)
        end = round(float(segment.get("end", 0)), 2)
        text = str(segment.get("text", "")).strip()
        lines.append(f"[{start}-{end}] {speaker}: {text}")
    return "\n".join(lines)


def ensure_ffmpeg_available() -> Path | None:
    existing = shutil.which("ffmpeg")
    if existing:
        return Path(existing)
    try:
        import imageio_ffmpeg  # type: ignore
    except ImportError:
        return None
    ffmpeg_exe = Path(imageio_ffmpeg.get_ffmpeg_exe())
    shim_dir = Path(__file__).resolve().parent / ".ffmpeg"
    shim_dir.mkdir(exist_ok=True)
    shim_path = shim_dir / "ffmpeg.exe"
    if not shim_path.exists():
        shutil.copyfile(ffmpeg_exe, shim_path)
    os.environ["PATH"] = f"{shim_dir}{os.pathsep}{os.environ.get('PATH', '')}"
    return shim_path


def split_audio_if_long(audio_path: Path, ffmpeg_path: Path | None, chunk_minutes: int) -> list[Path]:
    if not ffmpeg_path or chunk_minutes <= 0:
        return [audio_path]
    duration = audio_duration_seconds(audio_path, ffmpeg_path)
    if duration is None or duration <= chunk_minutes * 60:
        return [audio_path]

    temp_dir = Path(tempfile.mkdtemp(prefix="meeting_audio_chunks_"))
    output_pattern = temp_dir / "chunk_%03d.mp3"
    command = [
        str(ffmpeg_path),
        "-y",
        "-i",
        str(audio_path),
        "-vn",
        "-ar",
        "16000",
        "-ac",
        "1",
        "-b:a",
        "64k",
        "-f",
        "segment",
        "-segment_time",
        str(chunk_minutes * 60),
        str(output_pattern),
    ]
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    chunks = sorted(temp_dir.glob("chunk_*.mp3"))
    return chunks or [audio_path]


def audio_duration_seconds(audio_path: Path, ffmpeg_path: Path) -> float | None:
    command = [
        str(ffmpeg_path),
        "-i",
        str(audio_path),
        "-hide_banner",
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", result.stderr)
    if not match:
        return None
    hours, minutes, seconds = match.groups()
    return (int(hours) * 3600) + (int(minutes) * 60) + float(seconds)


def append_history(history_path: Path, report: dict) -> None:
    exists = history_path.exists()
    with history_path.open("a", newline="", encoding="utf-8") as file:
        fieldnames = [
            "timestamp", "meeting_id", "meeting_type", "pis_score", "verdict",
            "outcome_status", "actions", "decisions", "speakers",
        ]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        if not exists:
            writer.writeheader()
        writer.writerow({
            "timestamp": report["timestamp"],
            "meeting_id": report["meeting_id"],
            "meeting_type": report["meeting_type"],
            "pis_score": report["pis_score"],
            "verdict": report["verdict"],
            "outcome_status": report["outcome_realism"]["status"],
            "actions": report["meeting_metrics"]["total_actions"],
            "decisions": report["meeting_metrics"]["total_decisions"],
            "speakers": report["meeting_metrics"]["speaker_count"],
        })


def build_report(args: argparse.Namespace) -> dict:
    roles = load_roles(args.roles)
    if args.transcript:
        transcript = args.transcript.read_text(encoding="utf-8")
    elif args.audio:
        transcript = transcribe_audio(args.audio)
    else:
        raise SystemExit("Provide either --transcript or --audio.")

    turns = parse_transcript(transcript)
    if not turns:
        raise SystemExit("No speaker turns found. Use lines like 'Speaker A: text'.")

    speaker_stats, meeting_metrics = analyze_turns(turns, roles)
    score, verdict, components = score_pis(meeting_metrics, args.meeting_type)
    report = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "meeting_id": args.meeting_id or Path(args.transcript or args.audio).stem,
        "meeting_type": args.meeting_type,
        "pis_score": score,
        "verdict": verdict,
        "score_components": components,
        "meeting_metrics": meeting_metrics,
        "speakers": {speaker: asdict(stats) for speaker, stats in speaker_stats.items()},
        "outcome_realism": {},
    }
    report["outcome_realism"] = outcome_realism(report)
    return report


def build_report_from_text(
    transcript: str,
    roles: dict[str, str] | None = None,
    meeting_type: str = "goal-oriented",
    meeting_id: str = "meeting",
) -> dict:
    normalized_roles = {str(k): str(v).lower() for k, v in (roles or {}).items()}
    turns = parse_transcript(transcript)
    if not turns:
        raise ValueError("No speaker turns found. Use lines like 'Speaker A: text'.")

    speaker_stats, meeting_metrics = analyze_turns(turns, normalized_roles)
    score, verdict, components = score_pis(meeting_metrics, meeting_type)
    report = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "meeting_id": meeting_id or "meeting",
        "meeting_type": meeting_type,
        "pis_score": score,
        "verdict": verdict,
        "score_components": components,
        "meeting_metrics": meeting_metrics,
        "speakers": {speaker: asdict(stats) for speaker, stats in speaker_stats.items()},
        "outcome_realism": {},
        "analysis_source": "python",
    }
    report["outcome_realism"] = outcome_realism(report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze meeting transcripts/audio for PIS and collaboration patterns.")
    parser.add_argument("--transcript", type=Path, help="Speaker-labeled transcript text file.")
    parser.add_argument("--audio", type=Path, help="Audio/video file. Requires optional Whisper package.")
    parser.add_argument("--roles", type=Path, help="JSON mapping speaker labels to roles.")
    parser.add_argument("--meeting-type", choices=["goal-oriented", "exploratory"], default="goal-oriented")
    parser.add_argument("--meeting-id", help="Stable meeting label for history tracking.")
    parser.add_argument("--history", type=Path, help="CSV file to append PIS history.")
    parser.add_argument("--out", type=Path, help="JSON report output path.")
    args = parser.parse_args()

    report = build_report(args)
    output = json.dumps(report, indent=2)
    print(output)
    if args.out:
        args.out.write_text(output + "\n", encoding="utf-8")
    if args.history:
        append_history(args.history, report)


if __name__ == "__main__":
    main()
