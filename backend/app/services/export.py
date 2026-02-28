"""
services/export.py — Generate DOCX and PDF export from a questionnaire.

Both formats:
  - Preserve original question order
  - Keep question text unchanged
  - Insert AI answer below each question
  - Include numbered citations (REF-XX §Y.Z — Section Title)
  - Mark "Not Found" questions with a red notice
  - Show confidence score

DOCX uses python-docx (Word-compatible, editable).
PDF  uses reportlab (non-editable, presentation-ready).
"""
import io
from datetime import datetime, timezone

# ── DOCX ────────────────────────────────────────────────────────
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── PDF ─────────────────────────────────────────────────────────
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    Table, TableStyle, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER


# ────────────────────────────────────────────────────────────────
# Shared helpers
# ────────────────────────────────────────────────────────────────

def _confidence_label(score: float) -> str:
    pct = round(score * 100)
    if pct == 0:   return f"N/A"
    if pct >= 88:  return f"{pct}% (High)"
    if pct >= 65:  return f"{pct}% (Medium)"
    return f"{pct}% (Low — Review Recommended)"


def _format_citations(evidence: list[dict]) -> list[str]:
    """Return deduplicated citation strings like 'REF-02 §3.1 — Encryption at Rest'."""
    seen, lines = set(), []
    for e in sorted(evidence, key=lambda x: x.get("rank", 99)):
        doc   = e.get("filename", "").split("/")[-1].replace(".pdf", "").replace(".txt", "")
        sec   = e.get("section_ref", "") or ""
        title = e.get("section_title", "") or ""
        key   = f"{doc}{sec}"
        if key not in seen:
            parts = [p for p in [doc, sec, title] if p]
            lines.append(" — ".join(parts))
            seen.add(key)
    return lines


# ────────────────────────────────────────────────────────────────
# DOCX Generator
# ────────────────────────────────────────────────────────────────

def _add_docx_heading(doc: Document, text: str, level: int = 1):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT


def _set_cell_bg(cell, hex_color: str):
    """Set table cell background colour via direct XML (python-docx limitation)."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def generate_docx(
    questionnaire: dict,
    answers: list[dict],
    org_name: str = "EduVault",
) -> bytes:
    """
    Generate a Word document (DOCX) for the questionnaire answers.
    Returns raw bytes suitable for a FastAPI FileResponse.
    """
    doc = Document()

    # ── Page margins ────────────────────────────────────────────
    for section in doc.sections:
        section.top_margin    = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin   = Cm(2.5)
        section.right_margin  = Cm(2.5)

    # ── Cover / header ──────────────────────────────────────────
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_p.add_run(questionnaire.get("title", "Questionnaire"))
    run.bold = True; run.font.size = Pt(20); run.font.color.rgb = RGBColor(0x10, 0x84, 0xe8)

    meta_p = doc.add_paragraph()
    meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    answered   = sum(1 for a in answers if a.get("is_answered"))
    unanswered = len(answers) - answered
    ts = datetime.now(timezone.utc).strftime("%d %B %Y, %H:%M UTC")
    meta_p.add_run(
        f"Vendor: {questionnaire.get('vendor_name', 'N/A')}  ·  "
        f"Generated: {ts}  ·  "
        f"{answered} answered / {unanswered} unanswered  ·  "
        f"Prepared by: {org_name}"
    ).font.size = Pt(9)

    doc.add_paragraph()  # spacer

    # ── Coverage summary table ───────────────────────────────────
    total = len(answers)
    pct   = round(answered / total * 100, 1) if total else 0
    tbl   = doc.add_table(rows=1, cols=3)
    tbl.style = "Light Grid Accent 1"
    for i, (label, val, color) in enumerate([
        ("Total Questions", str(total),      "D6E4F0"),
        ("Answered",        str(answered),   "D5F5E3"),
        ("Unanswered",      str(unanswered), "FADBD8"),
    ]):
        cell = tbl.rows[0].cells[i]
        cell.text = f"{label}\n{val}"
        cell.paragraphs[0].runs[0].font.size = Pt(9)
        cell.paragraphs[0].runs[0].bold = True
        _set_cell_bg(cell, color)

    doc.add_paragraph()

    # ── Answer blocks ────────────────────────────────────────────
    for a in sorted(answers, key=lambda x: x.get("question_number", 0)):
        q_num  = a.get("question_number", "?")
        q_text = a.get("question_text", "")
        ans    = a.get("answer_text", "")
        is_ans = a.get("is_answered", False)
        conf   = a.get("confidence_score", 0.0)
        expl   = a.get("confidence_explanation", "")
        ev     = a.get("evidence", [])
        q_type = a.get("question_type", "standard")

        # Question heading
        qp = doc.add_paragraph()
        run = qp.add_run(f"Q{q_num}. {q_text}")
        run.bold = True
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)

        # Question type tag
        if q_type in ("trick", "ambiguous"):
            tag_p = doc.add_paragraph()
            tag_run = tag_p.add_run(f"  [{q_type.upper()} QUESTION]")
            tag_run.font.size = Pt(8)
            tag_run.font.color.rgb = RGBColor(
                0xe6, 0x7e, 0x00 if q_type == "ambiguous" else 0xFF
            )

        # Answer
        if not is_ans:
            ap = doc.add_paragraph()
            run = ap.add_run("⚠ Not Found in Reference Documents")
            run.bold = True; run.font.color.rgb = RGBColor(0xC0, 0x39, 0x2B)
            ep = doc.add_paragraph()
            ep.add_run(
                "No supporting evidence was found across all reference documents. "
                "Recommend manual escalation to compliance team."
            ).font.size = Pt(9)
        else:
            ap = doc.add_paragraph()
            ap.add_run(ans or "").font.size = Pt(10)

        # Confidence
        conf_p = doc.add_paragraph()
        cr = conf_p.add_run(f"Confidence: {_confidence_label(conf)}")
        cr.font.size = Pt(8.5)
        cr.font.color.rgb = RGBColor(0x5D, 0x6D, 0x7E)
        if expl:
            cr2 = conf_p.add_run(f"  ·  {expl}")
            cr2.font.size = Pt(8)
            cr2.font.color.rgb = RGBColor(0x7F, 0x8C, 0x8D)

        # Citations
        citations = _format_citations(ev)
        if citations:
            cit_p = doc.add_paragraph()
            cit_p.add_run("Citations:  ").bold = True
            cit_p.runs[0].font.size = Pt(9)
            for i, c in enumerate(citations, 1):
                run = cit_p.add_run(f"[{i}] {c}   ")
                run.font.size = Pt(8.5)
                run.font.color.rgb = RGBColor(0x21, 0x61, 0x8A)

        # Separator
        sep = doc.add_paragraph("─" * 80)
        sep.runs[0].font.size = Pt(7)
        sep.runs[0].font.color.rgb = RGBColor(0xCC, 0xCC, 0xCC)

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.read()


# ────────────────────────────────────────────────────────────────
# PDF Generator
# ────────────────────────────────────────────────────────────────

_INDIGO  = colors.HexColor("#3B4FC8")
_DARK    = colors.HexColor("#1A1A2E")
_GREEN   = colors.HexColor("#1E8449")
_RED     = colors.HexColor("#C0392B")
_AMBER   = colors.HexColor("#D68910")
_GREY    = colors.HexColor("#7F8C8D")
_LGREY   = colors.HexColor("#F2F3F4")


def _pdf_styles():
    base = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle("title", parent=base["Title"],
            fontSize=18, textColor=_INDIGO, spaceAfter=4, alignment=TA_CENTER),
        "meta": ParagraphStyle("meta", parent=base["Normal"],
            fontSize=8, textColor=_GREY, spaceAfter=14, alignment=TA_CENTER),
        "question": ParagraphStyle("question", parent=base["Normal"],
            fontSize=11, fontName="Helvetica-Bold", textColor=_DARK,
            spaceBefore=14, spaceAfter=4),
        "qtype": ParagraphStyle("qtype", parent=base["Normal"],
            fontSize=8, textColor=_AMBER, spaceAfter=3),
        "answer": ParagraphStyle("answer", parent=base["Normal"],
            fontSize=10, leftIndent=12, spaceAfter=4, leading=14),
        "not_found": ParagraphStyle("not_found", parent=base["Normal"],
            fontSize=10, fontName="Helvetica-Bold", textColor=_RED,
            leftIndent=12, spaceAfter=2),
        "not_found_sub": ParagraphStyle("not_found_sub", parent=base["Normal"],
            fontSize=8.5, textColor=_GREY, leftIndent=12, spaceAfter=4),
        "confidence": ParagraphStyle("confidence", parent=base["Normal"],
            fontSize=8, textColor=_GREY, leftIndent=12, spaceAfter=3),
        "citation_label": ParagraphStyle("citation_label", parent=base["Normal"],
            fontSize=8.5, fontName="Helvetica-Bold", leftIndent=12, spaceAfter=2),
        "citation": ParagraphStyle("citation", parent=base["Normal"],
            fontSize=8.5, textColor=_INDIGO, leftIndent=20, spaceAfter=1),
    }
    return styles


def generate_pdf(
    questionnaire: dict,
    answers: list[dict],
    org_name: str = "EduVault",
) -> bytes:
    """
    Generate a PDF document for the questionnaire answers.
    Returns raw bytes suitable for a FastAPI FileResponse.
    """
    buffer  = io.BytesIO()
    doc     = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2.5*cm, bottomMargin=2.5*cm,
    )
    styles  = _pdf_styles()
    story   = []

    # ── Cover ────────────────────────────────────────────────────
    story.append(Paragraph(questionnaire.get("title", "Questionnaire"), styles["title"]))

    answered   = sum(1 for a in answers if a.get("is_answered"))
    unanswered = len(answers) - answered
    total      = len(answers)
    ts         = datetime.now(timezone.utc).strftime("%d %B %Y, %H:%M UTC")
    pct        = round(answered / total * 100, 1) if total else 0

    story.append(Paragraph(
        f"Vendor: <b>{questionnaire.get('vendor_name', 'N/A')}</b> &nbsp;·&nbsp; "
        f"Generated: {ts} &nbsp;·&nbsp; Prepared by: {org_name}",
        styles["meta"],
    ))

    # ── Coverage summary bar ─────────────────────────────────────
    summary_data = [
        ["Total", "Answered", "Unanswered", "Coverage"],
        [str(total), str(answered), str(unanswered), f"{pct}%"],
    ]
    summary_tbl = Table(summary_data, colWidths=[3.5*cm]*4)
    summary_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), _INDIGO),
        ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
        ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",   (0,0), (-1,1), 9),
        ("ALIGN",      (0,0), (-1,-1), "CENTER"),
        ("ROWBACKGROUNDS", (0,1), (-1,1), [_LGREY]),
        ("GRID",       (0,0), (-1,-1), 0.5, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(summary_tbl)
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc")))
    story.append(Spacer(1, 6))

    # ── Answer blocks ────────────────────────────────────────────
    for a in sorted(answers, key=lambda x: x.get("question_number", 0)):
        q_num  = a.get("question_number", "?")
        q_text = a.get("question_text", "")
        ans    = a.get("answer_text", "")
        is_ans = a.get("is_answered", False)
        conf   = a.get("confidence_score", 0.0)
        expl   = a.get("confidence_explanation", "")
        ev     = a.get("evidence", [])
        q_type = a.get("question_type", "standard")

        block = []

        # Question
        block.append(Paragraph(f"Q{q_num}. {q_text}", styles["question"]))
        if q_type in ("trick", "ambiguous"):
            block.append(Paragraph(f"[{q_type.upper()} QUESTION]", styles["qtype"]))

        # Answer
        if not is_ans:
            block.append(Paragraph("⚠ Not Found in Reference Documents", styles["not_found"]))
            block.append(Paragraph(
                "No supporting evidence found. Recommend manual escalation.",
                styles["not_found_sub"],
            ))
        else:
            block.append(Paragraph(ans or "", styles["answer"]))

        # Confidence
        block.append(Paragraph(
            f"<b>Confidence:</b> {_confidence_label(conf)}" +
            (f" — {expl}" if expl else ""),
            styles["confidence"],
        ))

        # Citations
        citations = _format_citations(ev)
        if citations:
            block.append(Paragraph("Citations:", styles["citation_label"]))
            for i, c in enumerate(citations, 1):
                block.append(Paragraph(f"[{i}] {c}", styles["citation"]))

        block.append(Spacer(1, 4))
        block.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor("#dddddd")))
        story.append(KeepTogether(block))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
