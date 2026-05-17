from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


OUT = "AI_Meeting_Productivity_Progress_Update.pptx"

NAVY = RGBColor(23, 32, 42)
TEAL = RGBColor(15, 118, 110)
RED = RGBColor(180, 35, 24)
GOLD = RGBColor(161, 92, 0)
MUTED = RGBColor(91, 103, 118)
LIGHT = RGBColor(246, 247, 249)
WHITE = RGBColor(255, 255, 255)


def add_title(slide, title, subtitle=None):
    box = slide.shapes.add_textbox(Inches(0.55), Inches(0.35), Inches(12.2), Inches(0.8))
    frame = box.text_frame
    frame.clear()
    p = frame.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(30)
    p.font.color.rgb = NAVY
    if subtitle:
        sub = slide.shapes.add_textbox(Inches(0.58), Inches(1.02), Inches(11.5), Inches(0.35))
        sf = sub.text_frame
        sf.text = subtitle
        sf.paragraphs[0].font.size = Pt(12)
        sf.paragraphs[0].font.color.rgb = MUTED


def add_footer(slide, text="AI Meeting Productivity Analyzer | Progress Update"):
    box = slide.shapes.add_textbox(Inches(0.55), Inches(7.1), Inches(12.2), Inches(0.25))
    frame = box.text_frame
    frame.text = text
    frame.paragraphs[0].font.size = Pt(9)
    frame.paragraphs[0].font.color.rgb = MUTED


def add_bullets(slide, x, y, w, h, items, size=18, color=NAVY):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    for index, item in enumerate(items):
        p = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.space_after = Pt(8)
    return box


def add_card(slide, x, y, w, h, title, body, accent=TEAL):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = RGBColor(215, 221, 228)
    shape.line.width = Pt(1)
    tab = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.08), Inches(h))
    tab.fill.solid()
    tab.fill.fore_color.rgb = accent
    tab.line.color.rgb = accent
    title_box = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.15), Inches(w - 0.35), Inches(0.35))
    tf = title_box.text_frame
    tf.text = title
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.size = Pt(14)
    tf.paragraphs[0].font.color.rgb = NAVY
    body_box = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.62), Inches(w - 0.35), Inches(h - 0.75))
    bf = body_box.text_frame
    bf.word_wrap = True
    bf.text = body
    bf.paragraphs[0].font.size = Pt(12)
    bf.paragraphs[0].font.color.rgb = MUTED


def add_metric(slide, x, y, w, h, label, value, accent=TEAL):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = accent
    shape.line.color.rgb = accent
    label_box = slide.shapes.add_textbox(Inches(x + 0.15), Inches(y + 0.15), Inches(w - 0.3), Inches(0.25))
    label_box.text_frame.text = label
    label_box.text_frame.paragraphs[0].font.size = Pt(10)
    label_box.text_frame.paragraphs[0].font.color.rgb = WHITE
    value_box = slide.shapes.add_textbox(Inches(x + 0.15), Inches(y + 0.5), Inches(w - 0.3), Inches(0.5))
    value_box.text_frame.text = value
    value_box.text_frame.paragraphs[0].font.size = Pt(24)
    value_box.text_frame.paragraphs[0].font.bold = True
    value_box.text_frame.paragraphs[0].font.color.rgb = WHITE


def add_arrow_flow(slide, labels, y=2.7):
    x = 0.75
    for index, label in enumerate(labels):
        add_card(slide, x, y, 1.75, 1.0, label, "", TEAL if index % 2 == 0 else GOLD)
        if index < len(labels) - 1:
            arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 1.78), Inches(y + 0.28), Inches(0.45), Inches(0.34))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = MUTED
            arrow.line.color.rgb = MUTED
        x += 2.18


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

blank = prs.slide_layouts[6]


# 1
slide = prs.slides.add_slide(blank)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = LIGHT
title = slide.shapes.add_textbox(Inches(0.75), Inches(1.35), Inches(8.2), Inches(1.2))
title.text_frame.text = "AI Meeting Productivity Analyzer"
title.text_frame.paragraphs[0].font.size = Pt(38)
title.text_frame.paragraphs[0].font.bold = True
title.text_frame.paragraphs[0].font.color.rgb = NAVY
sub = slide.shapes.add_textbox(Inches(0.8), Inches(2.45), Inches(7.4), Inches(0.7))
sub.text_frame.text = "Progress Update: audio-to-transcript prototype, role-aware scoring, and professor demo UI"
sub.text_frame.paragraphs[0].font.size = Pt(18)
sub.text_frame.paragraphs[0].font.color.rgb = MUTED
add_metric(slide, 9.5, 1.2, 2.6, 1.25, "Current Demo", "Working")
add_metric(slide, 9.5, 2.7, 2.6, 1.25, "Audio Path", "Whisper")
add_metric(slide, 9.5, 4.2, 2.6, 1.25, "Date", "Apr 2026")
add_footer(slide)


# 2
slide = prs.slides.add_slide(blank)
add_title(slide, "Professor Feedback Addressed", "The project is now framed as social/cognitive trace interpretation, not only NLP extraction.")
add_card(slide, 0.7, 1.55, 3.8, 1.4, "Hierarchical roles", "Speaker roles now influence interpretation of participation, agreement, and hierarchy pressure.", TEAL)
add_card(slide, 4.8, 1.55, 3.8, 1.4, "Goal vs Explore", "The same transcript is scored differently depending on whether the meeting should decide or explore.", GOLD)
add_card(slide, 8.9, 1.55, 3.8, 1.4, "Effective vs make-work", "The system flags cases where positive tone lacks real actions, decisions, or outcome evidence.", RED)
add_card(slide, 0.7, 3.45, 3.8, 1.4, "PIS history", "Runs are saved with outcome labels so scores can be compared with later realistic outcomes.", TEAL)
add_card(slide, 4.8, 3.45, 3.8, 1.4, "NLP complexity", "The current prototype separates transcription from diarization and makes the limitation explicit.", GOLD)
add_card(slide, 8.9, 3.45, 3.8, 1.4, "Testing workflow", "Short test audio, long-audio chunking, transcript PDF export, and demo mode are now implemented.", TEAL)
add_footer(slide)


# 3
slide = prs.slides.add_slide(blank)
add_title(slide, "Current Working Pipeline")
add_arrow_flow(slide, ["Audio Upload", "Whisper", "Transcript", "PIS Engine", "Demo/PDF", "History"], y=2.5)
add_bullets(slide, 0.9, 4.35, 11.8, 1.25, [
    "Web app runs locally through Python server at http://127.0.0.1:8765/",
    "Audio path uses Whisper and a local ffmpeg helper.",
    "Transcript path supports Goal vs Explore scoring and professor-facing interpretation."
], size=17)
add_footer(slide)


# 4
slide = prs.slides.add_slide(blank)
add_title(slide, "Speaker Role and Hierarchy Model")
add_card(slide, 0.8, 1.45, 2.8, 1.45, "Facilitator", "Questions, summaries, and turn-taking are treated as productive coordination.", TEAL)
add_card(slide, 3.85, 1.45, 2.8, 1.45, "Manager / Executive", "Agreement after high-power statements may signal hierarchy pressure, not true consensus.", RED)
add_card(slide, 6.9, 1.45, 2.8, 1.45, "Expert", "Technical objections and blockers are interpreted as useful risk evidence.", GOLD)
add_card(slide, 9.95, 1.45, 2.8, 1.45, "Participant", "Talk time and action ownership are interpreted relative to expected contribution.", TEAL)
add_bullets(slide, 1.0, 3.55, 11.5, 1.6, [
    "Progress: role JSON exists in technical mode; demo mode hides it for a cleaner presentation.",
    "Limitation: automatic diarization is not yet implemented, so speaker labels are best when transcript is already labeled.",
    "Research framing: this limitation supports the claim that transcript interpretation is non-trivial."
], size=17)
add_footer(slide)


# 5
slide = prs.slides.add_slide(blank)
add_title(slide, "Goal vs Explore Scoring")
add_card(slide, 0.9, 1.5, 5.6, 2.0, "Goal-Oriented Meeting", "Rewards decisions, action items, owners, deadlines, blocker resolution, and operational follow-through.", TEAL)
add_card(slide, 6.85, 1.5, 5.6, 2.0, "Exploratory Meeting", "Rewards useful questions, uncertainty reduction, alternatives, participation balance, and avoiding premature closure.", GOLD)
add_metric(slide, 2.0, 4.25, 2.6, 1.1, "Sample Goal PIS", "3.48", TEAL)
add_metric(slide, 5.35, 4.25, 2.6, 1.1, "Explore PIS", "-4.39", RED)
add_bullets(slide, 1.0, 5.75, 11.2, 0.75, [
    "Key demo point: the same transcript can be productive for execution but weak for exploration."
], size=18)
add_footer(slide)


# 6
slide = prs.slides.add_slide(blank)
add_title(slide, "Implemented Demo Features")
add_card(slide, 0.7, 1.35, 3.8, 1.35, "Audio Upload", "Upload audio, transcribe with Whisper, analyze with Python PIS engine.", TEAL)
add_card(slide, 4.8, 1.35, 3.8, 1.35, "Professor Demo Mode", "Clean presentation view: no raw JSON, no role editor, no transcript editor.", GOLD)
add_card(slide, 8.9, 1.35, 3.8, 1.35, "Transcript PDF", "Generated transcript can be saved using browser Save as PDF.", TEAL)
add_card(slide, 0.7, 3.15, 3.8, 1.35, "PIS History", "Stores previous runs and human outcome labels in browser local storage.", TEAL)
add_card(slide, 4.8, 3.15, 3.8, 1.35, "Comparison Panel", "Scores transcript as Goal and Explore side by side.", GOLD)
add_card(slide, 8.9, 3.15, 3.8, 1.35, "Test Audio", "Multiple generated files for goal, exploration, make-work, and hierarchy-pressure scenarios.", TEAL)
add_footer(slide)


# 7
slide = prs.slides.add_slide(blank)
add_title(slide, "Testing Evidence")
add_metric(slide, 0.9, 1.45, 2.7, 1.2, "Goal Audio", "7.76", TEAL)
add_metric(slide, 4.0, 1.45, 2.7, 1.2, "Sample Audio", "4.45", TEAL)
add_metric(slide, 7.1, 1.45, 2.7, 1.2, "Controlled Text", "3.48", GOLD)
add_metric(slide, 10.2, 1.45, 2.7, 1.2, "Explore Fit", "-4.39", RED)
add_bullets(slide, 0.9, 3.3, 11.8, 2.4, [
    "Whisper transcription works for generated MP3 test files.",
    "The web upload endpoint returns a PIS report and transcript.",
    "Long audio is slower, so the project includes chunking and long-audio notes.",
    "Current audio transcription does not perform diarization; speaker-labeled transcripts remain the best role-analysis input."
], size=18)
add_footer(slide)


# 8
slide = prs.slides.add_slide(blank)
add_title(slide, "Limitations Learned")
add_card(slide, 0.8, 1.45, 3.8, 1.55, "Long audio is slow", "45-50 minute audio can take a long time on CPU, so chunks are recommended.", RED)
add_card(slide, 4.8, 1.45, 3.8, 1.55, "Whisper is not diarization", "Whisper creates text, but it does not reliably separate Speaker A/B/C by itself.", GOLD)
add_card(slide, 8.8, 1.45, 3.8, 1.55, "Scores need calibration", "PIS weights are interpretable prototype weights, not final validated measures.", TEAL)
add_bullets(slide, 1.0, 3.75, 11.2, 1.6, [
    "These limitations align with the professor's point that NLP and social-trace interpretation are non-trivial.",
    "The prototype intentionally separates what works now from what needs deeper modeling next."
], size=18)
add_footer(slide)


# 9
slide = prs.slides.add_slide(blank)
add_title(slide, "Next Development Steps")
add_bullets(slide, 0.95, 1.55, 11.4, 4.6, [
    "Add automatic speaker diarization with pyannote.audio or another diarization model.",
    "Improve long-audio UX with background jobs and progress tracking.",
    "Calibrate PIS weights using multiple meeting samples and human outcome labels.",
    "Compare AI verdicts with later real outcomes: completed, reopened, no change, partially completed.",
    "Package final project with short demo audio and documented test cases."
], size=20)
add_footer(slide)


# 10
slide = prs.slides.add_slide(blank)
add_title(slide, "Progress Summary")
add_card(slide, 0.9, 1.45, 3.7, 2.1, "What is working", "Local web app, audio upload, Whisper transcription, Goal/Explore scoring, history, transcript PDF, demo mode.", TEAL)
add_card(slide, 4.85, 1.45, 3.7, 2.1, "What is research-worthy", "The project interprets transcripts through role hierarchy, meeting purpose, social acceptability, and outcome realism.", GOLD)
add_card(slide, 8.8, 1.45, 3.7, 2.1, "What remains", "Full diarization, larger evaluation set, PIS calibration, and long-audio progress tracking.", RED)
quote = slide.shapes.add_textbox(Inches(1.2), Inches(4.45), Inches(10.9), Inches(1.0))
quote.text_frame.text = "Main claim: meeting productivity is not just what was said; it depends on who said it, why the meeting existed, and whether the outcome was realistic."
quote.text_frame.paragraphs[0].font.size = Pt(20)
quote.text_frame.paragraphs[0].font.bold = True
quote.text_frame.paragraphs[0].font.color.rgb = NAVY
quote.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
add_footer(slide)


prs.save(OUT)
print(f"Created {OUT}")
