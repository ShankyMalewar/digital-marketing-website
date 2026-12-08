import base64
import io
import re

from docx import Document
from pypdf import PdfReader


def extract_resume_text(file_name: str | None, file_data: str | None) -> str:
    if not file_name or not file_data:
        return ""

    try:
        raw = base64.b64decode(file_data, validate=True)
    except Exception:
        return ""

    lowered = file_name.lower()

    try:
        if lowered.endswith(".pdf"):
            reader = PdfReader(io.BytesIO(raw))
            return "\n".join(page.extract_text() or "" for page in reader.pages).strip()

        if lowered.endswith(".docx"):
            document = Document(io.BytesIO(raw))
            return "\n".join(paragraph.text for paragraph in document.paragraphs).strip()

        if lowered.endswith((".txt", ".md")):
            return raw.decode("utf-8", errors="ignore").strip()
    except Exception:
        return ""

    return ""


def scan_resume_fit(text: str) -> dict:
    has_design = bool(re.search(r"design|photoshop|illustrator|canva|figma|graphic", text, re.I))
    has_video = bool(re.search(r"video|editing|premiere|after effects|reel|motion", text, re.I))
    has_marketing = bool(re.search(r"social media|seo|ads|content|copywriting|marketing", text, re.I))
    score = min(45 + (18 if has_design else 0) + (18 if has_video else 0) + (14 if has_marketing else 0), 95)

    strengths = []
    if has_design:
        strengths.append("Design or visual creation experience matches Graphic Designer needs.")
    if has_video:
        strengths.append("Video or motion experience matches Video Editor needs.")
    if has_marketing:
        strengths.append("Marketing/content exposure fits AR Digitals' agency workflow.")
    if not strengths:
        strengths.append("The profile can still be considered if the portfolio or work samples are strong.")

    return {
        "score": score,
        "strengths": strengths,
        "suggestions": [
            "Add portfolio or work sample links.",
            "Mention tools clearly, like Canva, Photoshop, Illustrator, Premiere Pro, After Effects, or Figma.",
            "Add 2-3 measurable project outcomes if available.",
        ],
    }
