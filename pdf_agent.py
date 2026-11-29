import re

from reportlab.lib import colors

from reportlab.platypus import (
    Table,
    TableStyle,
    KeepTogether,
)

from io import BytesIO
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape
import re

from graphviz import Source
from PIL import Image as PILImage

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image,
    PageBreak,
    XPreformatted,
)

from notes_agent import (
    generate_offline_notes,
    generate_study_notes,
)

from visual_agent import generate_visual_learning
from curriculum import get_topics


PDF_TYPES = (
    "notes",
    "visual",
    "study_pack",
)

DIFFICULTIES = (
    "beginner",
    "intermediate",
    "advanced",
)

DIAGRAM_TYPES = (
    "flowchart",
    "concept_map",
    "execution",
)

NOTE_TYPES = (
    "detailed",
    "summary",
    "exam",
    "cheatsheet",
    "practice",
)


def validate_pdf_request(
    student_id,
    topic,
    pdf_type="study_pack",
    difficulty=None,
    note_type="detailed",
):
    if not isinstance(student_id, str):
        raise ValueError("Invalid student ID.")

    if not student_id.strip():
        raise ValueError("Student ID cannot be empty.")

    if topic not in get_topics():
        raise ValueError("Invalid learning topic.")

    if pdf_type not in PDF_TYPES:
        raise ValueError("Invalid PDF type.")

    if difficulty is not None:
        if difficulty not in DIFFICULTIES:
            raise ValueError("Invalid difficulty.")

    if note_type not in NOTE_TYPES:
        raise ValueError("Invalid notes format.")


def safe_filename(value):
    value = str(value).lower().strip()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_") or "document"


def get_pdf_styles():
    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="LearnPilotTitle",
            fontName="Helvetica-Bold",
            fontSize=25,
            leading=30,
            textColor=colors.HexColor("#172554"),
            alignment=TA_CENTER,
            spaceAfter=18,
        )
    )

    styles.add(
        ParagraphStyle(
            name="LearnPilotSubtitle",
            fontSize=12,
            leading=17,
            textColor=colors.HexColor("#475569"),
            alignment=TA_CENTER,
            spaceAfter=12,
        )
    )

    styles.add(
        ParagraphStyle(
            name="LearnPilotHeading",
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=20,
            textColor=colors.HexColor("#1D4ED8"),
            spaceBefore=14,
            spaceAfter=8,
            keepWithNext=True,
        )
    )

    styles.add(
        ParagraphStyle(
            name="LearnPilotBody",
            fontSize=10,
            leading=15,
            spaceAfter=7,
            textColor=colors.HexColor("#1E293B"),
            splitLongWords=True,
        )
    )

    styles.add(
        ParagraphStyle(
            name="LearnPilotCode",
            fontName="Courier",
            fontSize=8,
            leading=12,
            backColor=colors.HexColor("#F1F5F9"),
            borderPadding=8,
            spaceBefore=5,
            spaceAfter=10,
        )
    )

    return styles


def format_inline(text):
    text = escape(str(text))

    text = re.sub(
        r"\*\*(.+?)\*\*",
        r"<b>\1</b>",
        text,
    )

    text = re.sub(
        r"`([^`]+)`",
        r'<font name="Courier">\1</font>',
        text,
    )

    return text


def markdown_to_elements(markdown, styles):
    elements = []
    code_lines = []
    inside_code = False

    lines = str(markdown).splitlines()

    def flush_code():
        if not code_lines:
            return

        code_block = XPreformatted(
            escape("\n".join(code_lines)),
            styles["LearnPilotCode"],
        )

        # Keep short code examples together.
        # Allow longer examples to split across pages.
        if len(code_lines) <= 15:
            elements.append(
                KeepTogether([code_block])
            )
        else:
            elements.append(code_block)

        code_lines.clear()

    def parse_table_row(line):
        return [
            cell.strip()
            for cell in line.strip().strip("|").split("|")
        ]

    def is_table_separator(line):
        cells = parse_table_row(line)

        return bool(cells) and all(
            re.fullmatch(r":?-{3,}:?", cell)
            for cell in cells
        )

    def create_table(rows):
        column_count = max(
            len(row) for row in rows
        )

        table_data = []

        for row_index, row in enumerate(rows):
            padded_row = row + [""] * (
                column_count - len(row)
            )

            formatted_row = []

            for cell in padded_row:
                content = format_inline(cell)

                if row_index == 0:
                    content = f"<b>{content}</b>"

                formatted_row.append(
                    Paragraph(
                        content,
                        styles["LearnPilotBody"],
                    )
                )

            table_data.append(formatted_row)

        table = Table(
            table_data,
            repeatRows=1,
            hAlign="LEFT",
        )

        table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#DBEAFE"),
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#F8FAFC"),
                    ],
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#CBD5E1"),
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
            ])
        )

        return table

    index = 0

    while index < len(lines):
        raw_line = lines[index]
        line = raw_line.strip()

        # Markdown fenced code blocks
        if line.startswith("```"):
            if inside_code:
                flush_code()

            inside_code = not inside_code
            index += 1
            continue

        if inside_code:
            code_lines.append(raw_line)
            index += 1
            continue

        # Markdown tables
        if (
            "|" in line
            and index + 1 < len(lines)
            and is_table_separator(
                lines[index + 1].strip()
            )
        ):
            table_rows = [
                parse_table_row(line)
            ]

            index += 2

            while index < len(lines):
                table_line = lines[index].strip()

                if not table_line or "|" not in table_line:
                    break

                table_rows.append(
                    parse_table_row(table_line)
                )

                index += 1

            elements.append(Spacer(1, 8))
            elements.append(
                create_table(table_rows)
            )
            elements.append(Spacer(1, 12))

            continue

        # Empty lines
        if not line:
            elements.append(Spacer(1, 5))

        # Horizontal separators
        elif line == "---":
            elements.append(Spacer(1, 12))

        # Markdown headings
        elif line.startswith("#"):
            heading = line.lstrip("#").strip()

            elements.append(
                Paragraph(
                    format_inline(heading),
                    styles["LearnPilotHeading"],
                )
            )

        # Bullet points
        elif line.startswith(("- ", "* ")):
            elements.append(
                Paragraph(
                    format_inline(line[2:]),
                    styles["LearnPilotBody"],
                    bulletText="\u2022",
                )
            )

        # Numbered lists
        elif re.match(r"^\d+\.\s+", line):
            elements.append(
                Paragraph(
                    format_inline(line),
                    styles["LearnPilotBody"],
                )
            )

        # Normal paragraphs
        else:
            elements.append(
                Paragraph(
                    format_inline(line),
                    styles["LearnPilotBody"],
                )
            )

        index += 1

    flush_code()

    return elements



def render_diagram(dot_source):
    if not isinstance(dot_source, str):
        raise ValueError("Invalid diagram source.")

    if not dot_source.strip():
        raise ValueError("Diagram source is empty.")

    graph = Source(dot_source)

    png_bytes = graph.pipe(format="png")

    return png_bytes


def create_diagram_element(png_bytes):
    image_buffer = BytesIO(png_bytes)

    with PILImage.open(image_buffer) as image:
        width, height = image.size

    max_width = 6.3 * inch
    max_height = 6.5 * inch

    scale = min(
        max_width / width,
        max_height / height,
    )

    image_buffer.seek(0)

    return Image(
        image_buffer,
        width=width * scale,
        height=height * scale,
    )


def add_page_footer(canvas, doc):
    canvas.saveState()

    page_width, _ = A4

    canvas.setStrokeColor(
        colors.HexColor("#CBD5E1")
    )

    canvas.line(
        40,
        42,
        page_width - 40,
        42,
    )

    canvas.setFont("Helvetica", 8)

    canvas.setFillColor(
        colors.HexColor("#64748B")
    )

    canvas.drawString(
        40,
        28,
        "LearnPilot AI 2.0 | Personalized Learning",
    )

    canvas.drawRightString(
        page_width - 40,
        28,
        f"Page {doc.page}",
    )

    canvas.restoreState()


def build_pdf_document(
    student_id,
    topic,
    difficulty,
    pdf_type,
    notes=None,
    diagrams=None,
):
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=60,
        title=f"LearnPilot AI - {topic}",
        author="LearnPilot AI 2.0",
    )

    styles = get_pdf_styles()
    elements = []

    elements.append(
        Paragraph(
            "LearnPilot AI 2.0",
            styles["LearnPilotTitle"],
        )
    )

    elements.append(
        Paragraph(
            "Personalized Learning Resources",
            styles["LearnPilotSubtitle"],
        )
    )

    elements.append(Spacer(1, 15))

    metadata = {
        "Student": student_id,
        "Subject": "Python Programming Fundamentals",
        "Module": topic,
        "Difficulty": str(difficulty).title(),
        "Document": pdf_type.replace("_", " ").title(),
        "Generated": datetime.now().strftime(
            "%B %d, %Y"
        ),
    }

    for label, value in metadata.items():
        elements.append(
            Paragraph(
                f"<b>{escape(label)}:</b> "
                f"{escape(str(value))}",
                styles["LearnPilotBody"],
            )
        )

    elements.append(Spacer(1, 15))

    if notes:
        elements.append(
            Paragraph(
                "Personalized Study Notes",
                styles["LearnPilotHeading"],
            )
        )

        elements.extend(
            markdown_to_elements(notes, styles)
        )

    if diagrams:
        for diagram in diagrams:
            elements.append(PageBreak())

            elements.append(
                Paragraph(
                    escape(diagram["title"]),
                    styles["LearnPilotHeading"],
                )
            )

            elements.append(
                create_diagram_element(
                    diagram["image"]
                )
            )

            elements.append(Spacer(1, 12))

            if diagram.get("grounding"):
                elements.append(
                    Paragraph(
                        "Source: "
                        + escape(
                            str(diagram["grounding"])
                        ),
                        styles["LearnPilotBody"],
                    )
                )

    document.build(
        elements,
        onFirstPage=add_page_footer,
        onLaterPages=add_page_footer,
    )

    return buffer.getvalue()


def generate_learning_pdf(
    student_id,
    topic,
    pdf_type="study_pack",
    difficulty=None,
    note_type="detailed",
    api_key=None,
    model="gpt-4.1-mini",
    db_path=None,
):
    validate_pdf_request(
        student_id,
        topic,
        pdf_type,
        difficulty,
        note_type,
    )

    notes = None
    diagrams = []
    resolved_difficulty = difficulty
    notes_mode = "not included"

    if pdf_type in ("notes", "study_pack"):

        if api_key:
            try:
                notes_result = generate_study_notes(
                    student_id=student_id,
                    topic=topic,
                    api_key=api_key,
                    note_type=note_type,
                    difficulty=difficulty,
                    model=model,
                    db_path=db_path,
                )

                notes_mode = "AI-assisted"

            except Exception as exc:
                import logging

                logging.getLogger(__name__).warning(
                    "AI study notes generation failed (%s). "
                    "Using offline curriculum fallback.",
                    type(exc).__name__,
                )

                notes_result = generate_offline_notes(
                    student_id=student_id,
                    topic=topic,
                    difficulty=difficulty,
                    db_path=db_path,
                )

                notes_mode = "offline"

        else:
            notes_result = generate_offline_notes(
                student_id=student_id,
                topic=topic,
                difficulty=difficulty,
                db_path=db_path,
            )

            notes_mode = "offline"

        notes = notes_result["notes"]

        resolved_difficulty = (
            notes_result.get("difficulty")
            or resolved_difficulty
        )
        
    if pdf_type in ("visual", "study_pack"):

        for diagram_type in DIAGRAM_TYPES:

            visual_result = generate_visual_learning(
                student_id=student_id,
                topic=topic,
                diagram_type=diagram_type,
                difficulty=resolved_difficulty,
                db_path=db_path,
            )

            resolved_difficulty = (
                visual_result.get("difficulty")
                or resolved_difficulty
            )

            png_bytes = render_diagram(
                visual_result["dot"]
            )

            diagrams.append(
                {
                    "title": (
                        f"{topic} - "
                        f"{diagram_type.replace('_', ' ').title()}"
                    ),
                    "image": png_bytes,
                    "grounding": visual_result.get(
                        "grounding", ""
                    ),
                }
            )

    resolved_difficulty = (
        resolved_difficulty or "beginner"
    )

    pdf_bytes = build_pdf_document(
        student_id=student_id,
        topic=topic,
        difficulty=resolved_difficulty,
        pdf_type=pdf_type,
        notes=notes,
        diagrams=diagrams,
    )

    filename = (
        f"learnpilot_{safe_filename(topic)}_"
        f"{safe_filename(resolved_difficulty)}_"
        f"{pdf_type}.pdf"
    )

    return {
        "student_id": student_id,
        "topic": topic,
        "difficulty": resolved_difficulty,
        "pdf_type": pdf_type,
        "filename": filename,
        "pdf_bytes": pdf_bytes,
        "mime_type": "application/pdf",
        "size_bytes": len(pdf_bytes),
        "diagram_count": len(diagrams),
        "includes_notes": notes is not None,
        "notes_mode": notes_mode,
    }


def save_learning_pdf(result, output_dir="."):
    pdf_bytes = result["pdf_bytes"]

    if not pdf_bytes.startswith(b"%PDF"):
        raise ValueError("Invalid PDF content.")

    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)

    filename = Path(result["filename"]).name

    path = directory / filename
    path.write_bytes(pdf_bytes)

    return str(path)


def get_pdf_types():
    return list(PDF_TYPES)


if __name__ == "__main__":
    print("=" * 60)
    print("LearnPilot AI 2.0 PDF Generation Agent")
    print("=" * 60)

    print("\nAvailable learning modules:")

    for index, topic in enumerate(
        get_topics(), start=1
    ):
        print(f"{index}. {topic}")

    print("\nAvailable PDF formats:")

    for pdf_type in PDF_TYPES:
        print("-", pdf_type)

    print("\nSupported difficulty levels:")

    for difficulty in DIFFICULTIES:
        print("-", difficulty.title())

    print("\nSupported diagrams:")

    for diagram_type in DIAGRAM_TYPES:
        print("-", diagram_type)

    print("\nOffline PDF generation: Available")
    print("AI-assisted notes: Available")
    print("Graphviz diagrams: Available")
    print("PDF download support: Available")

    print("\nPDF Generation Agent loaded successfully.")