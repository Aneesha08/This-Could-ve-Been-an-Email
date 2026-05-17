from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt


OUT = "AI_Meeting_Productivity_3_Slide_Progress.pptx"

NAVY = RGBColor(23, 32, 42)
TEAL = RGBColor(15, 118, 110)
GOLD = RGBColor(161, 92, 0)
RED = RGBColor(180, 35, 24)
MUTED = RGBColor(91, 103, 118)
LIGHT = RGBColor(246, 247, 249)
WHITE = RGBColor(255, 255, 255)


def add_title(slide, title, subtitle=None):
    box = slide.shapes.add_textbox(Inches(0.55), Inches(0.35), Inches(12.2), Inches(0.75))
    frame = box.text_frame
    frame.clear()
    p = frame.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(30)
    p.font.color.rgb = NAVY
    if subtitle:
        sub = slide.shapes.add_textbox(Inches(0.58), Inches(1.0), Inches(11.8), Inches(0.35))
        sf = sub.text_frame
        sf.text = subtitle
        sf.paragraphs[0].font.size = Pt(13)
        sf.paragraphs[0].font.color.rgb = MUTED


def add_card(slide, x, y, w, h, title, body, accent=TEAL):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = RGBColor(215, 221, 228)
    tab = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.08), Inches(h))
    tab.fill.solid()
    tab.fill.fore_color.rgb = accent
    tab.line.color.rgb = accent

    title_box = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.15), Inches(w - 0.35), Inches(0.35))
    tf = title_box.text_frame
    tf.text = title
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.size = Pt(15)
    tf.paragraphs[0].font.color.rgb = NAVY

    body_box = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.62), Inches(w - 0.35), Inches(h - 0.72))
    bf = body_box.text_frame
    bf.word_wrap = True
    bf.text = body
    bf.paragraphs[0].font.size = Pt(12.5)
    bf.paragraphs[0].font.color.rgb = MUTED


def add_bullets(slide, x, y, w, h, items, size=18):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    for i, item in enumerate(items):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = NAVY
        p.space_after = Pt(8)


def add_footer(slide):
    box = slide.shapes.add_textbox(Inches(0.55), Inches(7.1), Inches(12.2), Inches(0.25))
    frame = box.text_frame
    frame.text = "AI Meeting Productivity Analyzer | Progress summary for Apr 21, 2026"
    frame.paragraphs[0].font.size = Pt(9)
    frame.paragraphs[0].font.color.rgb = MUTED


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


# Slide 1
slide = prs.slides.add_slide(blank)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = LIGHT
add_title(slide, "AI Meeting Productivity Analyzer", "Individual research project progress update")
add_card(
    slide,
    0.8,
    1.55,
    5.8,
    2.0,
    "Major Objective",
    "Build an AI-assisted system that analyzes meeting audio/transcripts to estimate whether a meeting produced realistic collaborative value or mostly socially acceptable make-work.",
    TEAL,
)
add_card(
    slide,
    6.95,
    1.55,
    5.6,
    2.0,
    "Core Research Focus",
    "Treat meeting transcripts as social and cognitive traces: speaker role, hierarchy, meeting purpose, questions, decisions, actions, blockers, and outcomes affect interpretation.",
    GOLD,
)
add_bullets(
    slide,
    0.95,
    4.1,
    11.3,
    1.6,
    [
        "Participants: Individual project",
        "Current prototype: local web app with audio upload, Whisper transcription, PIS scoring, comparison view, history, and transcript PDF export",
        "Main contribution: context-sensitive productivity interpretation rather than simple action-item counting",
    ],
    18,
)
add_footer(slide)


# Slide 2
slide = prs.slides.add_slide(blank)
add_title(slide, "Major Milestones Accomplished", "Design, specification, implementation, testing, and expected results")
add_card(
    slide,
    0.65,
    1.35,
    3.95,
    1.35,
    "Design + Specification",
    "Defined Goal vs Explore meeting models, role hierarchy model, PIS components, make-work risk, outcome realism, and PIS history.",
    TEAL,
)
add_card(
    slide,
    4.7,
    1.35,
    3.95,
    1.35,
    "Implementation",
    "Built Python analyzer, local server, browser UI, audio upload, Whisper transcription, transcript PDF export, test audio generation, and long-audio chunking.",
    GOLD,
)
add_card(
    slide,
    8.75,
    1.35,
    3.95,
    1.35,
    "Testing",
    "Generated test audio for goal-oriented, exploratory, make-work, and hierarchy-pressure cases; verified sample audio and transcript reports.",
    TEAL,
)
add_bullets(
    slide,
    0.9,
    3.35,
    11.6,
    2.2,
    [
        "Expected result: Goal meetings score higher when they contain action items, decisions, owners, and resolved blockers.",
        "Expected result: Explore meetings score higher when they contain useful questions, alternatives, and balanced discussion.",
        "Expected conclusion: meeting productivity depends on meeting purpose and speaker hierarchy, not only positive tone or word count.",
        "Current limitation: Whisper transcribes audio but does not automatically perform full speaker diarization; speaker labeling remains a next step.",
    ],
    17,
)
add_footer(slide)


# Slide 3
slide = prs.slides.add_slide(blank)
add_title(slide, "Changes from Original Proposal", "What changed and why")
add_card(
    slide,
    0.7,
    1.35,
    3.8,
    1.5,
    "From one PIS formula to context-sensitive scoring",
    "Reason: professor feedback emphasized that goal-oriented and exploratory meetings should not be interpreted with the same productivity model.",
    TEAL,
)
add_card(
    slide,
    4.8,
    1.35,
    3.8,
    1.5,
    "Added speaker role / hierarchy model",
    "Reason: agreement, silence, interruption, and participation mean different things depending on speaker role and organizational power.",
    GOLD,
)
add_card(
    slide,
    8.9,
    1.35,
    3.8,
    1.5,
    "Added make-work and realism checks",
    "Reason: organizations may reward socially acceptable meetings even when they produce inefficient or unrealistic outcomes.",
    RED,
)
add_card(
    slide,
    0.7,
    3.35,
    3.8,
    1.5,
    "Added PIS history and outcome labels",
    "Reason: one meeting score is not enough; scores should be compared against later outcomes such as completed, reopened, or no change.",
    TEAL,
)
add_card(
    slide,
    4.8,
    3.35,
    3.8,
    1.5,
    "Separated transcription from diarization",
    "Reason: Whisper identifies what was said, but automatic speaker identification is a separate, non-trivial speech-processing problem.",
    GOLD,
)
add_card(
    slide,
    8.9,
    3.35,
    3.8,
    1.5,
    "Refocused demo on audio upload",
    "Reason: testing should start from realistic meeting recordings, while advanced transcript/role editing remains available for technical evaluation.",
    TEAL,
)
add_footer(slide)


prs.save(OUT)
print(f"Created {OUT}")
