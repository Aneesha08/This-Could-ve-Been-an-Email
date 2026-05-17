const positiveWords = new Set([
  "agree", "clear", "confirmed", "good", "great", "helpful", "progress",
  "resolved", "support", "thanks", "useful", "valuable", "yes"
]);

const negativeWords = new Set([
  "blocked", "confused", "delay", "difficult", "issue", "problem",
  "stuck", "unclear", "waste", "wrong"
]);

const fillers = ["um", "uh", "like", "you know", "sort of", "kind of", "basically"];
const historyStorageKey = "meeting-productivity-pis-history-v1";
const outcomeLabels = ["unknown", "completed", "partially_completed", "no_change", "reopened"];
const rolePower = {
  executive: 5,
  manager: 4,
  facilitator: 3,
  client: 3,
  expert: 3,
  participant: 2,
  observer: 1,
  unknown: 2
};

const samples = {
  goal: `[0.0-4.0] Speaker A: Let us use this meeting to confirm the launch plan and identify any blockers.
[4.1-9.0] Speaker B: I agree. We need to finalize the customer email by Friday and I will own that.
[9.1-14.0] Speaker C: The only issue is that the analytics dashboard is still unclear and may delay reporting.
[14.1-18.0] Speaker A: Good. What action would resolve that blocker?
[18.1-24.0] Speaker C: I can follow up with data engineering today and confirm the dashboard status by Monday.
[24.1-28.0] Speaker D: I will update the support notes after the email is approved.
[28.1-32.0] Speaker B: Decision confirmed. We will launch after analytics validation.`,
  explore: `[0.0-5.0] Speaker A: Today is exploratory, so I want us to ask what problem the tool should really solve.
[5.1-12.0] Speaker C: What if the main issue is not meeting length but unclear ownership after the meeting?
[12.1-18.0] Speaker D: I agree, and I wonder whether silence from junior people changes the transcript interpretation.
[18.1-24.0] Speaker B: That is useful. We should not decide too early, but we can compare three possible scoring models.
[24.1-30.0] Speaker A: Good question. What evidence would tell us whether a meeting was real progress or make-work?
[30.1-36.0] Speaker C: We can track whether the same decision comes back next week, because reopened decisions signal weak outcomes.`
};

const form = document.querySelector("#analysis-form");
const transcript = document.querySelector("#transcript");
const rolesJson = document.querySelector("#roles-json");
const audioFile = document.querySelector("#audio-file");
const notice = document.querySelector("#notice");
const downloadButton = document.querySelector("#download-report");
const exportHistoryButton = document.querySelector("#export-history");
const clearHistoryButton = document.querySelector("#clear-history");
const historyChart = document.querySelector("#history-chart");
const comparisonButton = document.querySelector("#run-comparison");
const viewModeInputs = document.querySelectorAll("input[name='view-mode']");
const transcribeAudioButton = document.querySelector("#transcribe-audio");
const exportDemoPdfButton = document.querySelector("#export-demo-pdf");
const exportTranscriptPdfButton = document.querySelector("#export-transcript-pdf");

let currentReport = null;
let history = loadHistory();

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  await runAnalysis();
});

document.querySelector("#load-goal").addEventListener("click", async () => {
  transcript.value = samples.goal;
  document.querySelector("input[value='goal-oriented']").checked = true;
  await runAnalysis();
});

document.querySelector("#load-explore").addEventListener("click", async () => {
  transcript.value = samples.explore;
  document.querySelector("input[value='exploratory']").checked = true;
  await runAnalysis();
});

audioFile.addEventListener("change", () => {
  const file = audioFile.files[0];
  if (!file) {
    transcribeAudioButton.disabled = true;
    return;
  }
  transcript.value = "";
  currentReport = null;
  clearReportView();
  transcribeAudioButton.disabled = false;
  notice.textContent = `${file.name} selected. Previous transcript cleared. Click Transcribe Audio to generate a new transcript.`;
});

downloadButton.addEventListener("click", () => {
  if (!currentReport) return;
  const blob = new Blob([JSON.stringify(currentReport, null, 2)], { type: "application/json" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `${currentReport.meeting_id || "meeting"}-pis-report.json`;
  link.click();
  URL.revokeObjectURL(link.href);
});

exportHistoryButton.addEventListener("click", () => {
  exportHistoryCsv();
});

clearHistoryButton.addEventListener("click", () => {
  history = [];
  saveHistory();
  renderHistory();
  notice.textContent = "PIS history cleared.";
});

comparisonButton.addEventListener("click", async () => {
  await runComparison();
});

exportDemoPdfButton.addEventListener("click", () => {
  exportDemoPdf();
});

transcribeAudioButton.addEventListener("click", async () => {
  await transcribeSelectedAudio();
});

exportTranscriptPdfButton.addEventListener("click", () => {
  exportTranscriptPdf();
});

viewModeInputs.forEach((input) => {
  input.addEventListener("change", () => {
    applyViewMode();
  });
});

runAnalysis(false);
renderHistory();
runComparison(false);
applyViewMode();

async function runAnalysis(saveToHistory = true) {
  notice.textContent = "";

  let roles = {};
  try {
    roles = JSON.parse(rolesJson.value || "{}");
  } catch (error) {
    notice.textContent = "Roles JSON is not valid.";
    return;
  }

  const meetingType = document.querySelector("input[name='meeting-type']:checked").value;
  const meetingId = document.querySelector("#meeting-id").value.trim() || "meeting";
  let report = null;

  if (canUsePythonBackend()) {
    try {
      report = await analyzeWithPythonBackend(transcript.value, roles, meetingType, meetingId);
      notice.textContent = "Analyzed with the Python scoring engine.";
    } catch (error) {
      notice.textContent = `Python server unavailable, using browser scoring. ${error.message}`;
    }
  }

  if (!report) {
    const turns = parseTranscript(transcript.value);
    if (turns.length === 0) {
      notice.textContent = "No speaker turns found.";
      return;
    }

    const speakerStats = analyzeSpeakers(turns, roles);
    const metrics = buildMeetingMetrics(speakerStats);
    const scored = scorePis(metrics, meetingType);
    report = {
      timestamp: new Date().toISOString(),
      meeting_id: meetingId,
      meeting_type: meetingType,
      pis_score: scored.score,
      verdict: scored.verdict,
      score_components: scored.components,
      meeting_metrics: metrics,
      speakers: speakerStats,
      outcome_realism: classifyOutcomeRealism(scored.score, metrics),
      analysis_source: "browser"
    };
  }

  currentReport = report;
  if (saveToHistory) {
    addHistoryEntry(report);
  }
  renderReport(report);
}

function canUsePythonBackend() {
  return window.location.protocol === "http:" || window.location.protocol === "https:";
}

async function analyzeWithPythonBackend(transcriptText, roles, meetingType, meetingId) {
  const response = await fetch("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      transcript: transcriptText,
      roles,
      meeting_type: meetingType,
      meeting_id: meetingId
    })
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Analysis request failed.");
  }
  return data;
}

async function transcribeSelectedAudio() {
  const file = audioFile.files[0];
  if (!file) {
    notice.textContent = "Choose an audio or video file first.";
    return;
  }
  if (!canUsePythonBackend()) {
    notice.textContent = "Audio transcription needs the Python server. Run python meeting_server.py and open http://127.0.0.1:8765/.";
    return;
  }

  let roles = {};
  try {
    roles = JSON.parse(rolesJson.value || "{}");
  } catch (error) {
    notice.textContent = "Roles JSON is not valid.";
    return;
  }

  const formData = new FormData();
  formData.append("audio", file);
  formData.append("roles", JSON.stringify(roles));
  formData.append("meeting_type", document.querySelector("input[name='meeting-type']:checked").value);
  formData.append("meeting_id", document.querySelector("#meeting-id").value.trim() || file.name);

  transcribeAudioButton.disabled = true;
  transcript.value = "";
  clearReportView();
  notice.textContent = "Transcribing audio with the Python server...";
  try {
    const response = await fetch("/api/analyze-audio", {
      method: "POST",
      body: formData
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Audio analysis failed.");
    }
    if (data.transcript) {
      transcript.value = data.transcript;
    }
    currentReport = data;
    addHistoryEntry(data);
    renderReport(data);
    await runComparison(false);
    notice.textContent = "Audio transcribed and analyzed with the Python scoring engine.";
  } catch (error) {
    notice.textContent = error.message;
  } finally {
    transcribeAudioButton.disabled = false;
  }
}

function exportDemoPdf() {
  document.body.dataset.printTarget = "demo";
  const previousMode = document.querySelector("input[name='view-mode']:checked")?.value || "demo";
  document.querySelector("input[name='view-mode'][value='demo']").checked = true;
  applyViewMode();
  const restore = () => {
    const input = document.querySelector(`input[name='view-mode'][value='${previousMode}']`);
    if (input) input.checked = true;
    applyViewMode();
    delete document.body.dataset.printTarget;
    window.removeEventListener("afterprint", restore);
  };
  window.addEventListener("afterprint", restore);
  window.print();
}

function exportTranscriptPdf() {
  const meetingId = document.querySelector("#meeting-id").value.trim() || "meeting";
  const meetingType = document.querySelector("input[name='meeting-type']:checked").value;
  if (!transcript.value.trim()) {
    notice.textContent = "No transcript is available yet. Upload audio and click Transcribe Audio first.";
    return;
  }
  document.querySelector("#transcript-print-meta").textContent =
    `Meeting ID: ${meetingId} | Meeting type: ${meetingType} | Generated: ${new Date().toLocaleString()}`;
  document.querySelector("#transcript-print-text").textContent =
    transcript.value.trim() || "No speaker-labeled transcript is available yet.";
  document.body.dataset.printTarget = "transcript";
  const restore = () => {
    delete document.body.dataset.printTarget;
    window.removeEventListener("afterprint", restore);
  };
  window.addEventListener("afterprint", restore);
  window.print();
}

async function runComparison(showStatus = true) {
  let roles = {};
  try {
    roles = JSON.parse(rolesJson.value || "{}");
  } catch (error) {
    document.querySelector("#comparison-note").textContent = "Roles JSON is not valid.";
    return;
  }

  const meetingId = document.querySelector("#meeting-id").value.trim() || "meeting";
  comparisonButton.disabled = true;
  if (showStatus) {
    document.querySelector("#comparison-note").textContent = "Comparing meeting models...";
  }

  try {
    const reports = await Promise.all([
      buildComparisonReport("goal-oriented", roles, meetingId),
      buildComparisonReport("exploratory", roles, meetingId)
    ]);
    renderComparison(reports[0], reports[1]);
  } catch (error) {
    document.querySelector("#comparison-note").textContent = error.message;
  } finally {
    comparisonButton.disabled = false;
  }
}

async function buildComparisonReport(meetingType, roles, meetingId) {
  if (canUsePythonBackend()) {
    try {
      return await analyzeWithPythonBackend(transcript.value, roles, meetingType, `${meetingId}-${meetingType}`);
    } catch (error) {
      // Browser fallback below keeps the comparison usable from a static file or if the API is unavailable.
    }
  }

  const turns = parseTranscript(transcript.value);
  if (turns.length === 0) {
    throw new Error("No speaker turns found for comparison.");
  }
  const speakerStats = analyzeSpeakers(turns, roles);
  const metrics = buildMeetingMetrics(speakerStats);
  const scored = scorePis(metrics, meetingType);
  return {
    timestamp: new Date().toISOString(),
    meeting_id: `${meetingId}-${meetingType}`,
    meeting_type: meetingType,
    pis_score: scored.score,
    verdict: scored.verdict,
    score_components: scored.components,
    meeting_metrics: metrics,
    speakers: speakerStats,
    outcome_realism: classifyOutcomeRealism(scored.score, metrics),
    analysis_source: "browser"
  };
}

function renderComparison(goalReport, exploreReport) {
  const grid = document.querySelector("#comparison-grid");
  grid.innerHTML = "";
  [goalReport, exploreReport].forEach((report) => {
    const card = document.createElement("article");
    card.className = "comparison-card";
    card.innerHTML = `
      <span>${report.meeting_type === "goal-oriented" ? "Goal-Oriented" : "Exploratory"}</span>
      <strong>${Number(report.pis_score).toFixed(2)}</strong>
      <p>${escapeHtml(report.verdict)}</p>
      <dl>
        <div><dt>Actions</dt><dd>${report.meeting_metrics.total_actions}</dd></div>
        <div><dt>Decisions</dt><dd>${report.meeting_metrics.total_decisions}</dd></div>
        <div><dt>Questions</dt><dd>${report.meeting_metrics.total_questions}</dd></div>
        <div><dt>Realism</dt><dd>${escapeHtml(report.outcome_realism.status)}</dd></div>
      </dl>
    `;
    grid.appendChild(card);
  });

  const delta = round(goalReport.pis_score - exploreReport.pis_score, 2);
  const winner = delta > 0
    ? "goal-oriented"
    : delta < 0
      ? "exploratory"
      : "neither model";
  const source = goalReport.analysis_source === "python" && exploreReport.analysis_source === "python"
    ? "Python engine"
    : "browser fallback";
  document.querySelector("#comparison-note").textContent =
    `Delta: ${delta.toFixed(2)}. This transcript fits the ${winner} interpretation better under the current weights. Source: ${source}.`;
}

function parseTranscript(value) {
  const turns = [];
  const timedPattern = /^\s*\[?(\d{1,2}:\d{2}(?::\d{2})?|\d+(?:\.\d+)?)\s*-\s*(\d{1,2}:\d{2}(?::\d{2})?|\d+(?:\.\d+)?)\]?\s*([^:]+):\s*(.+)$/;
  const simplePattern = /^\s*([^:\n]{1,60}):\s*(.+)$/;
  let currentSpeaker = null;
  let currentText = [];

  function flush() {
    if (currentSpeaker && currentText.length > 0) {
      turns.push({ speaker: currentSpeaker.trim(), text: currentText.join(" ").trim() });
    }
    currentSpeaker = null;
    currentText = [];
  }

  value.split(/\r?\n/).forEach((rawLine) => {
    const line = rawLine.trim();
    if (!line) return;
    const timed = line.match(timedPattern);
    if (timed) {
      flush();
      turns.push({
        start: parseTimestamp(timed[1]),
        end: parseTimestamp(timed[2]),
        speaker: timed[3].trim(),
        text: timed[4].trim()
      });
      return;
    }
    const simple = line.match(simplePattern);
    if (simple) {
      flush();
      currentSpeaker = simple[1];
      currentText.push(simple[2]);
    } else if (currentSpeaker) {
      currentText.push(line);
    }
  });

  flush();
  return turns;
}

function parseTimestamp(value) {
  const parts = value.split(":").map(Number);
  if (parts.length === 1) return parts[0];
  if (parts.length === 2) return (parts[0] * 60) + parts[1];
  return (parts[0] * 3600) + (parts[1] * 60) + parts[2];
}

function analyzeSpeakers(turns, roles) {
  const grouped = new Map();
  turns.forEach((turn) => {
    if (!grouped.has(turn.speaker)) grouped.set(turn.speaker, []);
    grouped.get(turn.speaker).push(turn);
  });

  const interruptionRisk = estimateInterruptions(turns, roles);
  const stats = {};
  grouped.forEach((speakerTurns, speaker) => {
    const fullText = speakerTurns.map((turn) => turn.text).join(" ");
    const words = tokenize(fullText);
    const timedSeconds = speakerTurns
      .filter((turn) => Number.isFinite(turn.start) && Number.isFinite(turn.end))
      .map((turn) => Math.max(0, turn.end - turn.start));
    const talkSeconds = timedSeconds.length > 0
      ? timedSeconds.reduce((sum, value) => sum + value, 0)
      : words.length / 2.5;
    const lowerText = fullText.toLowerCase();
    const fillerHits = fillers.reduce((sum, filler) => sum + countSubstring(lowerText, filler), 0);

    stats[speaker] = {
      role: String(roles[speaker] || "unknown").toLowerCase(),
      word_count: words.length,
      turn_count: speakerTurns.length,
      talk_seconds: round(talkSeconds, 2),
      sentiment: round(sentimentScore(words), 3),
      questions: countSubstring(fullText, "?"),
      actions: countMatches(fullText, [
        /\b(i|we|you|they)\s+(will|can|should|need to|have to|plan to)\b/gi,
        /\b(action item|todo|follow up|take ownership|owner|deadline|by friday|by monday)\b/gi
      ]),
      blockers: countMatches(fullText, [
        /\b(blocked|stuck|unclear|confused|risk|issue|dependency|waiting on)\b/gi
      ]),
      decisions: countMatches(fullText, [
        /\b(decided|decision|agreed|approved|confirmed|finalize|we will go with)\b/gi
      ]),
      filler_ratio: round(fillerHits / Math.max(words.length, 1), 4),
      interruption_risk: round(interruptionRisk[speaker] || 0, 2)
    };
  });
  return stats;
}

function estimateInterruptions(turns, roles) {
  const risks = {};
  for (let index = 1; index < turns.length; index += 1) {
    const previous = turns[index - 1];
    const current = turns[index];
    if (!Number.isFinite(previous.end) || !Number.isFinite(current.start)) continue;
    const overlap = previous.end - current.start;
    if (overlap > 0) {
      const role = String(roles[current.speaker] || "unknown").toLowerCase();
      risks[current.speaker] = (risks[current.speaker] || 0) + Math.min(overlap, 5) * (rolePower[role] || rolePower.unknown);
    }
  }
  return risks;
}

function buildMeetingMetrics(speakerStats) {
  const speakers = Object.values(speakerStats);
  const talkTimes = speakers.map((speaker) => speaker.talk_seconds);
  const totalTalk = talkTimes.reduce((sum, value) => sum + value, 0);
  const maxTalk = Math.max(...talkTimes, 0);
  const minTalk = Math.min(...talkTimes, 0);
  return {
    speaker_count: speakers.length,
    duration_minutes_estimate: round(totalTalk / 60, 2),
    participation_balance: round(maxTalk > 0 ? minTalk / maxTalk : 0, 3),
    total_actions: sumMetric(speakers, "actions"),
    total_blockers: sumMetric(speakers, "blockers"),
    total_decisions: sumMetric(speakers, "decisions"),
    total_questions: sumMetric(speakers, "questions"),
    avg_sentiment: round(avgMetric(speakers, "sentiment"), 3),
    avg_filler_ratio: round(avgMetric(speakers, "filler_ratio"), 4),
    hierarchy_pressure: round(sumMetric(speakers, "interruption_risk") / Math.max(totalTalk, 1), 3)
  };
}

function scorePis(metrics, meetingType) {
  const minutes = Math.max(metrics.duration_minutes_estimate, 1);
  const actionDensity = metrics.total_actions / minutes;
  const blockerDensity = metrics.total_blockers / minutes;
  const decisionDensity = metrics.total_decisions / minutes;
  const questionDensity = metrics.total_questions / minutes;
  const components = meetingType === "exploratory"
    ? {
        sentiment: metrics.avg_sentiment * 2,
        useful_questions: Math.min(questionDensity, 1.2) * 2.5,
        participation_balance: metrics.participation_balance * 2,
        premature_decision_penalty: -Math.max(0, decisionDensity - 0.4) * 1.5,
        blocker_penalty: -blockerDensity * 1.2,
        filler_penalty: -metrics.avg_filler_ratio * 5,
        hierarchy_penalty: -metrics.hierarchy_pressure * 4
      }
    : {
        sentiment: metrics.avg_sentiment * 2,
        action_density: Math.min(actionDensity, 1.5) * 2.5,
        decision_density: Math.min(decisionDensity, 1) * 2,
        participation_balance: metrics.participation_balance * 1.5,
        blocker_penalty: -blockerDensity * 1.5,
        filler_penalty: -metrics.avg_filler_ratio * 5,
        hierarchy_penalty: -metrics.hierarchy_pressure * 4
      };

  Object.keys(components).forEach((key) => {
    components[key] = round(components[key], 3);
  });

  const rawScore = Object.values(components).reduce((sum, value) => sum + value, 0);
  const score = round(Math.max(-10, Math.min(10, rawScore)), 2);
  let verdict = "Unproductive";
  if (score >= 6) verdict = "Highly productive";
  else if (score >= 2) verdict = "Moderately productive";
  else if (score >= -2) verdict = "Low productivity / ambiguous";

  return { score, verdict, components };
}

function classifyOutcomeRealism(score, metrics) {
  if (score >= 4 && metrics.total_actions === 0 && metrics.total_decisions === 0) {
    return {
      status: "socially_acceptable_make_work_risk",
      reason: "Positive tone without decisions or owned actions can look successful while creating little operational value."
    };
  }
  if (metrics.hierarchy_pressure > 0.08) {
    return {
      status: "hierarchy_pressure_risk",
      reason: "High-power speakers may be shaping the transcript, so agreement should not be treated as reliable consensus."
    };
  }
  return {
    status: "plausible",
    reason: "The transcript contains enough concrete exchange signals for the verdict to be treated as a realistic first-pass estimate."
  };
}

function renderReport(report) {
  document.querySelector("#score").textContent = report.pis_score.toFixed(2);
  document.querySelector("#verdict").textContent = report.verdict;
  document.querySelector("#realism").textContent = report.outcome_realism.status;
  document.querySelector("#actions").textContent = report.meeting_metrics.total_actions;
  document.querySelector("#decisions").textContent = report.meeting_metrics.total_decisions;
  document.querySelector("#report-json").textContent = JSON.stringify(report, null, 2);
  downloadButton.disabled = false;

  renderComponents(report.score_components);
  renderSpeakers(report.speakers);
  renderDemo(report);
  renderHistory();
}

function clearReportView() {
  document.querySelector("#score").textContent = "--";
  document.querySelector("#verdict").textContent = "Waiting for analysis";
  document.querySelector("#realism").textContent = "--";
  document.querySelector("#actions").textContent = "--";
  document.querySelector("#decisions").textContent = "--";
  document.querySelector("#demo-score").textContent = "--";
  document.querySelector("#demo-verdict").textContent = "Waiting for transcription";
  document.querySelector("#demo-claim").textContent = "Upload audio and click Transcribe Audio to generate a fresh transcript.";
  document.querySelector("#demo-role").textContent = "--";
  document.querySelector("#demo-role-copy").textContent = "Speaker roles will be interpreted after analysis.";
  document.querySelector("#demo-pattern").textContent = "--";
  document.querySelector("#demo-pattern-copy").textContent = "Actions, questions, blockers, and participation will determine the pattern.";
  document.querySelector("#demo-realism").textContent = "--";
  document.querySelector("#demo-realism-copy").textContent = "The realism flag checks whether the transcript supports the verdict.";
  document.querySelector("#demo-takeaway").textContent = "A new recording is selected; transcribe it before exporting a transcript PDF.";
  document.querySelector("#report-json").textContent = "{}";
  document.querySelector("#component-bars").innerHTML = "";
  document.querySelector("#speaker-table").innerHTML = '<tr><td colspan="8">Run an analysis to populate speaker metrics.</td></tr>';
  downloadButton.disabled = true;
}

function applyViewMode() {
  const mode = document.querySelector("input[name='view-mode']:checked")?.value || "demo";
  document.body.dataset.mode = mode;
}

function renderDemo(report) {
  document.querySelector("#demo-score").textContent = Number(report.pis_score).toFixed(2);
  document.querySelector("#demo-verdict").textContent = report.verdict;
  document.querySelector("#demo-realism").textContent = titleize(report.outcome_realism.status);
  document.querySelector("#demo-realism-copy").textContent = report.outcome_realism.reason;
  document.querySelector("#demo-claim").textContent = buildDemoClaim(report);

  const roleSummary = summarizeRoles(report);
  document.querySelector("#demo-role").textContent = roleSummary.title;
  document.querySelector("#demo-role-copy").textContent = roleSummary.copy;

  const pattern = summarizePattern(report);
  document.querySelector("#demo-pattern").textContent = pattern.title;
  document.querySelector("#demo-pattern-copy").textContent = pattern.copy;
  document.querySelector("#demo-takeaway").textContent = buildDemoTakeaway(report, pattern.title);
}

function buildDemoClaim(report) {
  if (report.meeting_type === "exploratory") {
    return "This run evaluates whether the transcript broadens understanding without closing the problem too early.";
  }
  return "This run evaluates whether the transcript converts discussion into realistic decisions, owners, and next steps.";
}

function summarizeRoles(report) {
  const speakers = Object.entries(report.speakers || {});
  if (speakers.length === 0) {
    return { title: "No roles detected", copy: "Add speaker labels and role JSON to interpret hierarchy." };
  }
  const sorted = speakers
    .map(([speaker, stats]) => ({ speaker, ...stats }))
    .sort((a, b) => b.talk_seconds - a.talk_seconds);
  const lead = sorted[0];
  const pressure = report.meeting_metrics.hierarchy_pressure || 0;
  if (pressure > 0.08) {
    return {
      title: "Hierarchy Pressure",
      copy: `${lead.speaker} (${lead.role}) carries the strongest trace, and overlap/interruption signals suggest agreement may not equal consensus.`
    };
  }
  return {
    title: "Role-Aware Balance",
    copy: `${lead.speaker} (${lead.role}) contributes most, with participation balance at ${report.meeting_metrics.participation_balance}.`
  };
}

function summarizePattern(report) {
  const metrics = report.meeting_metrics;
  if (metrics.total_actions === 0 && metrics.total_decisions === 0 && report.pis_score >= 4) {
    return {
      title: "Make-Work Risk",
      copy: "The meeting sounds positive, but the transcript lacks owned actions or decisions."
    };
  }
  if (report.meeting_type === "exploratory" && metrics.total_questions >= metrics.total_decisions) {
    return {
      title: "Exploratory Sensemaking",
      copy: `${metrics.total_questions} questions and ${metrics.total_decisions} decisions suggest the group is still shaping the problem space.`
    };
  }
  if (metrics.total_actions > 0 || metrics.total_decisions > 0) {
    return {
      title: "Action-Oriented Coordination",
      copy: `${metrics.total_actions} action signals and ${metrics.total_decisions} decision signals indicate operational follow-through.`
    };
  }
  return {
    title: "Ambiguous Collaboration",
    copy: "The transcript has limited concrete evidence for either exploration or execution."
  };
}

function buildDemoTakeaway(report, patternTitle) {
  return `Research takeaway: this is a ${report.meeting_type} interpretation with a ${Number(report.pis_score).toFixed(2)} PIS. The detected pattern is ${patternTitle}, and the realism check is ${titleize(report.outcome_realism.status)}.`;
}

function addHistoryEntry(report) {
  const entry = {
    id: `${Date.now()}-${Math.random().toString(16).slice(2)}`,
    timestamp: report.timestamp,
    meeting_id: report.meeting_id,
    meeting_type: report.meeting_type,
    pis_score: report.pis_score,
    verdict: report.verdict,
    outcome_status: report.outcome_realism.status,
    human_outcome: "unknown",
    actions: report.meeting_metrics.total_actions,
    decisions: report.meeting_metrics.total_decisions,
    speakers: report.meeting_metrics.speaker_count,
    report
  };
  history = [entry, ...history].slice(0, 25);
  saveHistory();
}

function loadHistory() {
  try {
    const parsed = JSON.parse(localStorage.getItem(historyStorageKey) || "[]");
    return Array.isArray(parsed) ? parsed : [];
  } catch (error) {
    return [];
  }
}

function saveHistory() {
  try {
    localStorage.setItem(historyStorageKey, JSON.stringify(history));
  } catch (error) {
    notice.textContent = "History could not be saved in this browser, but the current report is still available.";
  }
}

function renderHistory() {
  const list = document.querySelector("#history-list");
  document.querySelector("#history-count").textContent = String(history.length);
  document.querySelector("#history-average").textContent = history.length
    ? round(history.reduce((sum, item) => sum + item.pis_score, 0) / history.length, 2).toFixed(2)
    : "--";
  document.querySelector("#history-best").textContent = history.length
    ? Math.max(...history.map((item) => item.pis_score)).toFixed(2)
    : "--";

  list.innerHTML = "";
  exportHistoryButton.disabled = history.length === 0;
  clearHistoryButton.disabled = history.length === 0;

  if (history.length === 0) {
    renderTrendChart();
    const empty = document.createElement("p");
    empty.className = "history-empty";
    empty.textContent = "No saved runs yet.";
    list.appendChild(empty);
    return;
  }

  history.forEach((item) => {
    const row = document.createElement("article");
    row.className = "history-row";
    row.innerHTML = `
      <div>
        <strong>${escapeHtml(item.meeting_id)}</strong>
        <span>${formatDate(item.timestamp)} | ${escapeHtml(item.meeting_type)} | ${escapeHtml(item.outcome_status)}</span>
      </div>
      <div class="history-score">
        <strong>${Number(item.pis_score).toFixed(2)}</strong>
        <span>${escapeHtml(item.verdict)}</span>
      </div>
      <label class="outcome-picker">
        <span>Outcome</span>
        <select data-outcome-id="${escapeHtml(item.id)}">
          ${outcomeLabels.map((label) => `<option value="${label}" ${label === (item.human_outcome || "unknown") ? "selected" : ""}>${label.replaceAll("_", " ")}</option>`).join("")}
        </select>
      </label>
      <button type="button" data-history-id="${escapeHtml(item.id)}">Load</button>
    `;
    row.querySelector("button").addEventListener("click", () => {
      currentReport = item.report;
      renderReport(item.report);
      notice.textContent = `Loaded history run for ${item.meeting_id}.`;
    });
    row.querySelector("select").addEventListener("change", (event) => {
      item.human_outcome = event.target.value;
      saveHistory();
      renderTrendChart();
      notice.textContent = `Outcome label updated for ${item.meeting_id}.`;
    });
    list.appendChild(row);
  });
  renderTrendChart();
}

function exportHistoryCsv() {
  if (history.length === 0) return;
  const columns = [
    "timestamp",
    "meeting_id",
    "meeting_type",
    "pis_score",
    "verdict",
    "outcome_status",
    "human_outcome",
    "actions",
    "decisions",
    "speakers"
  ];
  const rows = history.map((item) => columns.map((column) => csvCell(item[column])).join(","));
  const csv = `${columns.join(",")}\n${rows.join("\n")}\n`;
  const blob = new Blob([csv], { type: "text/csv" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "pis-history.csv";
  link.click();
  URL.revokeObjectURL(link.href);
}

function renderTrendChart() {
  if (!historyChart) return;
  const context = historyChart.getContext("2d");
  const width = historyChart.width;
  const height = historyChart.height;
  const padding = 34;
  context.clearRect(0, 0, width, height);
  context.fillStyle = "#ffffff";
  context.fillRect(0, 0, width, height);

  context.strokeStyle = "#d7dde4";
  context.lineWidth = 1;
  for (let index = 0; index <= 4; index += 1) {
    const y = padding + ((height - padding * 2) * index / 4);
    context.beginPath();
    context.moveTo(padding, y);
    context.lineTo(width - padding, y);
    context.stroke();
  }

  context.fillStyle = "#5b6776";
  context.font = "12px Segoe UI, Arial";
  context.fillText("+10", 6, padding + 4);
  context.fillText("0", 14, height / 2 + 4);
  context.fillText("-10", 6, height - padding + 4);

  const points = history
    .slice()
    .reverse()
    .map((item, index, items) => {
      const x = items.length === 1
        ? width / 2
        : padding + ((width - padding * 2) * index / (items.length - 1));
      const normalized = (10 - Number(item.pis_score)) / 20;
      const y = padding + ((height - padding * 2) * normalized);
      return { x, y, item };
    });

  if (points.length === 0) {
    context.fillStyle = "#5b6776";
    context.fillText("Run analyses to build a PIS trend.", padding, height / 2);
    return;
  }

  context.strokeStyle = "#0f766e";
  context.lineWidth = 3;
  context.beginPath();
  points.forEach((point, index) => {
    if (index === 0) context.moveTo(point.x, point.y);
    else context.lineTo(point.x, point.y);
  });
  context.stroke();

  points.forEach((point) => {
    context.beginPath();
    context.arc(point.x, point.y, 5, 0, Math.PI * 2);
    context.fillStyle = outcomeColor(point.item.human_outcome);
    context.fill();
    context.strokeStyle = "#ffffff";
    context.lineWidth = 2;
    context.stroke();
  });
}

function outcomeColor(outcome) {
  switch (outcome) {
    case "completed":
      return "#0f766e";
    case "partially_completed":
      return "#a15c00";
    case "no_change":
      return "#5b6776";
    case "reopened":
      return "#b42318";
    default:
      return "#17202a";
  }
}

function renderComponents(components) {
  const container = document.querySelector("#component-bars");
  container.innerHTML = "";
  const maxMagnitude = Math.max(...Object.values(components).map((value) => Math.abs(value)), 1);
  Object.entries(components).forEach(([name, value]) => {
    const row = document.createElement("div");
    row.className = "bar-row";
    const label = document.createElement("span");
    label.textContent = name.replaceAll("_", " ");
    const track = document.createElement("div");
    track.className = "bar-track";
    const fill = document.createElement("div");
    fill.className = `bar-fill ${value < 0 ? "bar-fill--negative" : "bar-fill--positive"}`;
    fill.style.width = `${Math.max(6, (Math.abs(value) / maxMagnitude) * 100)}%`;
    const amount = document.createElement("strong");
    amount.textContent = value.toFixed(2);
    track.appendChild(fill);
    row.append(label, track, amount);
    container.appendChild(row);
  });
}

function renderSpeakers(speakers) {
  const table = document.querySelector("#speaker-table");
  table.innerHTML = "";
  Object.entries(speakers).forEach(([speaker, stats]) => {
    const row = document.createElement("tr");
    [
      speaker,
      stats.role,
      stats.word_count,
      stats.turn_count,
      stats.actions,
      stats.blockers,
      stats.questions,
      stats.sentiment.toFixed(3)
    ].forEach((value) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      row.appendChild(cell);
    });
    table.appendChild(row);
  });
}

function tokenize(text) {
  return text.toLowerCase().match(/[a-zA-Z']+/g) || [];
}

function sentimentScore(words) {
  if (words.length === 0) return 0;
  const score = words.reduce((sum, word) => {
    if (positiveWords.has(word)) return sum + 1;
    if (negativeWords.has(word)) return sum - 1;
    return sum;
  }, 0);
  return Math.max(-1, Math.min(1, score / Math.sqrt(words.length)));
}

function countMatches(text, patterns) {
  return patterns.reduce((sum, pattern) => sum + (text.match(pattern) || []).length, 0);
}

function countSubstring(text, needle) {
  if (!needle) return 0;
  return (text.match(new RegExp(escapeRegExp(needle), "gi")) || []).length;
}

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function csvCell(value) {
  const text = String(value ?? "");
  return `"${text.replaceAll('"', '""')}"`;
}

function formatDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString([], {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit"
  });
}

function titleize(value) {
  return String(value || "")
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function sumMetric(items, key) {
  return items.reduce((sum, item) => sum + Number(item[key] || 0), 0);
}

function avgMetric(items, key) {
  if (items.length === 0) return 0;
  return sumMetric(items, key) / items.length;
}

function round(value, places) {
  const factor = 10 ** places;
  return Math.round(value * factor) / factor;
}
