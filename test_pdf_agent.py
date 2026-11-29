from io import BytesIO
import shutil

import pytest
from pypdf import PdfReader

import pdf_agent as pdf


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "test_pdf.db")


requires_graphviz = pytest.mark.skipif(
    shutil.which("dot") is None,
    reason="Native Graphviz is not installed.",
)


def test_available_pdf_types():
    assert set(pdf.get_pdf_types()) == {
        "notes",
        "visual",
        "study_pack",
    }


def test_valid_request():
    pdf.validate_pdf_request(
        "student_001",
        "Loops",
    )


@pytest.mark.parametrize(
    "student_id",
    ["", " ", None, 123],
)
def test_invalid_student(student_id):
    with pytest.raises(ValueError):
        pdf.validate_pdf_request(
            student_id,
            "Loops",
        )


def test_invalid_topic():
    with pytest.raises(ValueError):
        pdf.validate_pdf_request(
            "student_001",
            "Invalid Topic",
        )


def test_invalid_pdf_type():
    with pytest.raises(ValueError):
        pdf.validate_pdf_request(
            "student_001",
            "Loops",
            pdf_type="invalid",
        )


def test_invalid_difficulty():
    with pytest.raises(ValueError):
        pdf.validate_pdf_request(
            "student_001",
            "Loops",
            difficulty="expert",
        )


def test_invalid_note_type():
    with pytest.raises(ValueError):
        pdf.validate_pdf_request(
            "student_001",
            "Loops",
            note_type="invalid",
        )


@pytest.mark.parametrize(
    "difficulty",
    ["beginner", "intermediate", "advanced"],
)
def test_valid_difficulty(difficulty):
    pdf.validate_pdf_request(
        "student_001",
        "Loops",
        difficulty=difficulty,
    )


def test_safe_filename():
    assert (
        pdf.safe_filename("Lists and Dictionaries")
        == "lists_and_dictionaries"
    )


def test_empty_filename():
    assert pdf.safe_filename("") == "document"


def test_inline_formatting():
    result = pdf.format_inline("**Python**")
    assert result == "<b>Python</b>"


def test_escape_html():
    result = pdf.format_inline("x < 5")
    assert "&lt;" in result


def test_markdown_conversion():
    styles = pdf.get_pdf_styles()

    elements = pdf.markdown_to_elements(
        "# Python\n\n- Variables\n\n**Important**",
        styles,
    )

    assert len(elements) > 0


def test_code_block_conversion():
    styles = pdf.get_pdf_styles()

    elements = pdf.markdown_to_elements(
        "```python\nprint('Hello')\n```",
        styles,
    )

    assert len(elements) > 0


def test_invalid_diagram():
    with pytest.raises(ValueError):
        pdf.render_diagram("")


@requires_graphviz
def test_render_diagram():
    image = pdf.render_diagram(
        "digraph G { Start -> End }"
    )

    assert image.startswith(b"\x89PNG")


@requires_graphviz
def test_diagram_element():
    image = pdf.render_diagram(
        "digraph G { A -> B }"
    )

    element = pdf.create_diagram_element(image)

    assert element.drawWidth > 0
    assert element.drawHeight > 0


def test_basic_pdf_document():
    result = pdf.build_pdf_document(
        student_id="student_001",
        topic="Loops",
        difficulty="beginner",
        pdf_type="notes",
        notes="# Loops\nPython iteration.",
    )

    assert result.startswith(b"%PDF")


def test_pdf_text_content():
    result = pdf.build_pdf_document(
        student_id="student_001",
        topic="Loops",
        difficulty="beginner",
        pdf_type="notes",
        notes="Python iteration example.",
    )

    reader = PdfReader(BytesIO(result))

    text = "\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )

    assert "LearnPilot AI 2.0" in text
    assert "Loops" in text
    assert "student_001" in text
    assert "Python iteration example" in text


def test_offline_notes_pdf(db):
    result = pdf.generate_learning_pdf(
        "student_001",
        "Loops",
        pdf_type="notes",
        db_path=db,
    )

    assert result["includes_notes"] is True
    assert result["diagram_count"] == 0
    assert result["pdf_bytes"].startswith(b"%PDF")
    assert result["notes_mode"] == "offline"


@pytest.mark.parametrize(
    "topic",
    [
        "Variables",
        "Data Types",
        "Conditionals",
        "Loops",
        "Functions",
        "Lists and Dictionaries",
    ],
)
def test_all_learning_modules(topic, db):
    result = pdf.generate_learning_pdf(
        "student_001",
        topic,
        pdf_type="notes",
        db_path=db,
    )

    assert result["topic"] == topic
    assert result["size_bytes"] > 0


@pytest.mark.parametrize(
    "difficulty",
    ["beginner", "intermediate", "advanced"],
)
def test_pdf_difficulty(difficulty, db):
    result = pdf.generate_learning_pdf(
        "student_001",
        "Loops",
        pdf_type="notes",
        difficulty=difficulty,
        db_path=db,
    )

    assert result["difficulty"] == difficulty


@requires_graphviz
def test_visual_pdf(db):
    result = pdf.generate_learning_pdf(
        "student_001",
        "Loops",
        pdf_type="visual",
        db_path=db,
    )

    assert result["diagram_count"] == 3
    assert result["includes_notes"] is False


@requires_graphviz
def test_complete_study_pack(db):
    result = pdf.generate_learning_pdf(
        "student_001",
        "Loops",
        pdf_type="study_pack",
        db_path=db,
    )

    assert result["diagram_count"] == 3
    assert result["includes_notes"] is True

    reader = PdfReader(
        BytesIO(result["pdf_bytes"])
    )

    assert len(reader.pages) >= 4


def test_pdf_metadata(db):
    result = pdf.generate_learning_pdf(
        "student_001",
        "Variables",
        pdf_type="notes",
        db_path=db,
    )

    assert result["mime_type"] == "application/pdf"

    assert result["filename"].endswith(".pdf")

    assert result["size_bytes"] == len(
        result["pdf_bytes"]
    )


def test_save_pdf(db, tmp_path):
    result = pdf.generate_learning_pdf(
        "student_001",
        "Loops",
        pdf_type="notes",
        db_path=db,
    )

    path = pdf.save_learning_pdf(
        result,
        tmp_path,
    )

    assert path.endswith(".pdf")

    with open(path, "rb") as file:
        assert file.read().startswith(b"%PDF")


def test_invalid_pdf_export(tmp_path):
    with pytest.raises(ValueError):
        pdf.save_learning_pdf(
            {
                "filename": "invalid.pdf",
                "pdf_bytes": b"invalid",
            },
            tmp_path,
        )


def test_ai_notes_integration(monkeypatch, db):
    def mock_notes(**kwargs):
        return {
            "notes": "# AI Study Notes\nPython loops.",
            "difficulty": "intermediate",
        }

    monkeypatch.setattr(
        pdf,
        "generate_study_notes",
        mock_notes,
    )

    result = pdf.generate_learning_pdf(
        "student_001",
        "Loops",
        pdf_type="notes",
        api_key="mock-key",
        db_path=db,
    )

    assert result["notes_mode"] == "AI-assisted"
    assert result["difficulty"] == "intermediate"


def test_student_specific_content(db):
    result = pdf.generate_learning_pdf(
        "unique_student_123",
        "Loops",
        pdf_type="notes",
        db_path=db,
    )

    reader = PdfReader(
        BytesIO(result["pdf_bytes"])
    )

    text = "\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )

    assert "unique_student_123" in text