import json
import os
import sys
from typing import Any, Dict, List

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem,
    HRFlowable,
)


def _escape_latex(text: str) -> str:
    """Escape characters that are special inside LaTeX documents."""
    if not isinstance(text, str):
        text = str(text)
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    out = []
    for ch in text:
        out.append(replacements.get(ch, ch))
    return "".join(out)


def _latex_section(title: str) -> str:
    return "\n\\section*{%s}\n" % _escape_latex(title)


def to_latex(resume: Dict[str, Any]) -> str:
    """Render a parsed resume dictionary into a LaTeX document string."""
    parts: List[str] = []
    parts.append(
        "\\documentclass[11pt,a4paper]{article}\n"
        "\\usepackage[utf8]{inputenc}\n"
        "\\usepackage{geometry}\n"
        "\\geometry{margin=2cm}\n"
        "\\usepackage[hidelinks]{hyperref}\n"
        "\\setlength{\\parindent}{0pt}\n"
        "\\begin{document}\n"
    )

    basics = resume.get("basics", {})
    name = basics.get("name", "")
    label = basics.get("label", "")
    parts.append("\\begin{center}\n")
    parts.append("{\\Large \\textbf{%s}}\n" % _escape_latex(name))
    if label:
        parts.append("\\\\ {\\itshape %s}\n" % _escape_latex(label))
    contact = []
    for key in ("email", "phone", "url"):
        if basics.get(key):
            contact.append(_escape_latex(basics.get(key)))
    if contact:
        parts.append("\\\\ " + " $\\cdot$ ".join(contact) + "\n")
    parts.append("\\end{center}\n")

    summary = basics.get("summary")
    if summary:
        parts.append(_latex_section("Summary"))
        parts.append(_escape_latex(summary) + "\n")

    work = resume.get("work", [])
    if work:
        parts.append(_latex_section("Experience"))
        for job in work:
            company = _escape_latex(job.get("company", ""))
            position = _escape_latex(job.get("position", ""))
            dates = "%s -- %s" % (
                _escape_latex(job.get("startDate", "")),
                _escape_latex(job.get("endDate", "present")),
            )
            parts.append(
                "\\textbf{%s}, %s \\hfill {\\small %s}\n"
                % (company, position, dates)
            )
            if job.get("summary"):
                parts.append(_escape_latex(job.get("summary")) + "\n")
            for hl in job.get("highlights", []):
                parts.append("\\begin{itemize}\n\\item %s\n\\end{itemize}\n"
                              % _escape_latex(hl))

    education = resume.get("education", [])
    if education:
        parts.append(_latex_section("Education"))
        for ed in education:
            institution = _escape_latex(ed.get("institution", ""))
            area = _escape_latex(ed.get("area", ""))
            study = _escape_latex(ed.get("studyType", ""))
            dates = "%s -- %s" % (
                _escape_latex(ed.get("startDate", "")),
                _escape_latex(ed.get("endDate", "")),
            )
            parts.append(
                "\\textbf{%s} \\hfill {\\small %s}\n" % (institution, dates)
            )
            parts.append("%s, %s\n" % (study, area))

    skills = resume.get("skills", [])
    if skills:
        parts.append(_latex_section("Skills"))
        skill_text = ", ".join(
            _escape_latex(s.get("name", "")) for s in skills if isinstance(s, dict)
        )
        parts.append(skill_text + "\n")

    parts.append("\\end{document}\n")
    return "".join(parts)


def to_pdf(resume: Dict[str, Any], output_path: str) -> None:
    """Render a parsed resume dictionary into a PDF file using reportlab."""
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=resume.get("basics", {}).get("name", "Resume"),
    )

    styles = getSampleStyleSheet()
    name_style = ParagraphStyle(
        "Name", parent=styles["Title"], fontSize=20, spaceAfter=2, alignment=TA_LEFT
    )
    label_style = ParagraphStyle(
        "Label", parent=styles["Normal"], fontSize=11, textColor="#555555",
        spaceAfter=6,
    )
    heading_style = ParagraphStyle(
        "Heading", parent=styles["Heading2"], fontSize=13, spaceBefore=10,
        spaceAfter=4, textColor="#1a1a1a",
    )
    body_style = styles["Normal"]

    flow: List[Any] = []
    basics = resume.get("basics", {})
    flow.append(Paragraph(basics.get("name", ""), name_style))
    if basics.get("label"):
        flow.append(Paragraph(basics.get("label", ""), label_style))

    contact = []
    for key in ("email", "phone", "url"):
        if basics.get(key):
            contact.append(basics.get(key))
    if contact:
        flow.append(Paragraph("  |  ".join(contact), body_style))
    flow.append(Spacer(1, 4))
    flow.append(HRFlowable(width="100%", thickness=0.6, color="#999999"))
    flow.append(Spacer(1, 6))

    summary = basics.get("summary")
    if summary:
        flow.append(Paragraph("Summary", heading_style))
        flow.append(Paragraph(summary, body_style))

    work = resume.get("work", [])
    if work:
        flow.append(Paragraph("Experience", heading_style))
        for job in work:
            title = "%s, %s" % (
                job.get("company", ""), job.get("position", "")
            )
            dates = "%s - %s" % (
                job.get("startDate", ""), job.get("endDate", "present")
            )
            flow.append(Paragraph("<b>%s</b>" % title, body_style))
            flow.append(Paragraph("<i>%s</i>" % dates, body_style))
            if job.get("summary"):
                flow.append(Paragraph(job.get("summary"), body_style))
            highlights = job.get("highlights", [])
            if highlights:
                items = [ListItem(Paragraph(h, body_style)) for h in highlights]
                flow.append(ListFlowable(items, bulletType="bullet", leftIndent=12))

    education = resume.get("education", [])
    if education:
        flow.append(Paragraph("Education", heading_style))
        for ed in education:
            line = "%s - %s, %s (%s - %s)" % (
                ed.get("institution", ""),
                ed.get("area", ""),
                ed.get("studyType", ""),
                ed.get("startDate", ""),
                ed.get("endDate", ""),
            )
            flow.append(Paragraph(line, body_style))

    skills = resume.get("skills", [])
    if skills:
        flow.append(Paragraph("Skills", heading_style))
        skill_text = ", ".join(
            s.get("name", "") for s in skills if isinstance(s, dict)
        )
        flow.append(Paragraph(skill_text, body_style))

    doc.build(flow)


def main(argv: List[str]) -> int:
    if len(argv) not in (2, 3):
        print("usage: export.py <resume.json> [output.pdf]", file=sys.stderr)
        return 2

    json_path = argv[1]
    with open(json_path, "r", encoding="utf-8") as handle:
        resume = json.load(handle)

    tex = to_latex(resume)
    tex_path = os.path.splitext(json_path)[0] + ".tex"
    with open(tex_path, "w", encoding="utf-8") as handle:
        handle.write(tex)
    print("Wrote LaTeX to %s" % tex_path)

    pdf_path = argv[2] if len(argv) == 3 else (
        os.path.splitext(json_path)[0] + ".pdf"
    )
    try:
        to_pdf(resume, pdf_path)
        print("Wrote PDF to %s" % pdf_path)
    except ImportError:
        print("reportlab not installed; run: pip install -r requirements.txt",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
