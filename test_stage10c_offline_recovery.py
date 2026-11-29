
"""
LearnPilot AI 2.0
Stage 10C.6E - Offline Study Notes and PDF Recovery Tests

All AI failures are simulated.
No real OpenAI API requests are required.
Student records are stored in temporary test databases.
"""
import re
from io import BytesIO
from unittest.mock import Mock

import pytest
from pypdf import PdfReader

import notes_agent as notes
import pdf_agent as pdf

from student_memory import (
    initialize_memory,
    record_attempt,
)

# ============================================================
# 1. TEST CONFIGURATION
# ============================================================

FAKE_KEY = "fake-stage10c-test-key"

TOPICS = [
    "Variables",
    "Data Types",
    "Conditionals",
    "Loops",
    "Functions",
    "Lists and Dictionaries",
]

@pytest.fixture
def db(tmp_path):
    path = tmp_path / "stage10c_offline_test.db"

    initialize_memory(db_path=path)

    return path

def assert_displayed_score(notes_text, expected_score):
    """Verify the latest assessment percentage numerically."""
    match = re.search(
        r"Latest assessment:\*{0,2}\s*(\d+(?:\.\d+)?)%",
        notes_text,
        flags=re.IGNORECASE,
    )
    assert match is not None, "Latest assessment percentage is missing."
    assert float(match.group(1)) == float(expected_score), (
        f"Expected score {expected_score}, but found {match.group(1)}."
    )


def extract_pdf_text(pdf_bytes):
    reader = PdfReader(BytesIO(pdf_bytes))

    assert len(reader.pages) >= 1

    return "\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )

# ============================================================
# 2. OFFLINE STUDY NOTES
# ============================================================

@pytest.mark.parametrize("topic", TOPICS)
def test_offline_notes_all_modules(
    db,
    monkeypatch,
    topic,
):
    forbidden_api = Mock(
        side_effect=AssertionError(
            "Offline notes must not call the AI agent."
        )
    )

    monkeypatch.setattr(
        notes,
        "run_rag_tutor",
        forbidden_api,
    )

    result = notes.generate_offline_notes(
        student_id="offline_student",
        topic=topic,
        db_path=db,
    )

    assert result["topic"] == topic
    assert result["note_type"] == "offline"
    assert result["grounding"] == "Offline curriculum"
    assert result["sources"] == []

    assert topic in result["notes"]
    assert "Learning Objectives" in result["notes"]
    assert "Curriculum Overview" in result["notes"]
    assert "Python Example" in result["notes"]
    assert "No AI API request was made." in result["notes"]

    forbidden_api.assert_not_called()

# ============================================================
# 3. ADAPTIVE OFFLINE PERSONALIZATION
# ============================================================

@pytest.mark.parametrize(
    "score,expected_level,expected_action",
    [
        (40, "beginner", "reteach"),
        (75, "intermediate", "practice"),
        (90, "advanced", "advance"),
    ],
)
def test_offline_notes_preserve_adaptive_profile(
    db,
    score,
    expected_level,
    expected_action,
):
    student_id = "adaptive_offline_student"

    record_attempt(
        student_id,
        "Variables",
        score,
        db_path=db,
    )

    result = notes.generate_offline_notes(
        student_id=student_id,
        topic="Variables",
        db_path=db,
    )

    assert result["score"] == score
    assert result["difficulty"] == expected_level
    assert result["action"] == expected_action
    assert_displayed_score(result["notes"], score)

# ============================================================
# 4. OFFLINE PDF CONTENT VERIFICATION
# ============================================================

@pytest.mark.parametrize("topic", TOPICS)
def test_offline_pdf_content_all_modules(
    db,
    monkeypatch,
    topic,
):
    forbidden_ai = Mock(
        side_effect=AssertionError(
            "Offline PDF must not call AI notes."
        )
    )

    monkeypatch.setattr(
        pdf,
        "generate_study_notes",
        forbidden_ai,
    )

    result = pdf.generate_learning_pdf(
        student_id="offline_pdf_student",
        topic=topic,
        pdf_type="notes",
        api_key=None,
        db_path=db,
    )

    assert result["notes_mode"] == "offline"
    assert result["includes_notes"] is True
    assert result["diagram_count"] == 0
    assert result["pdf_bytes"].startswith(b"%PDF")

    assert result["size_bytes"] == len(
        result["pdf_bytes"]
    )

    text = extract_pdf_text(result["pdf_bytes"])

    assert "LearnPilot AI 2.0" in text
    assert topic in text
    assert "Learning Objectives" in text
    assert "Curriculum Overview" in text
    assert "No AI API request was made." in text

    forbidden_ai.assert_not_called()

# ============================================================
# 5. PDF GENERATION DURING AI FAILURE
# ============================================================

@pytest.mark.parametrize(
    "error",
    [
        ConnectionError(
            "Simulated OpenAI connection failure"
        ),
        TimeoutError(
            "Simulated OpenAI timeout"
        ),
        RuntimeError(
            "Simulated AI generation failure"
        ),
    ],
    ids=[
        "connection_failure",
        "timeout",
        "generation_failure",
    ],
)
def test_pdf_recovers_from_ai_failure(
    db,
    monkeypatch,
    error,
):
    student_id = "pdf_recovery_student"

    record_attempt(
        student_id,
        "Variables",
        75,
        db_path=db,
    )

    failed_ai = Mock(side_effect=error)

    monkeypatch.setattr(
        pdf,
        "generate_study_notes",
        failed_ai,
    )

    result = pdf.generate_learning_pdf(
        student_id=student_id,
        topic="Variables",
        pdf_type="notes",
        api_key=FAKE_KEY,
        db_path=db,
    )

    assert result["notes_mode"] == "offline"
    assert result["difficulty"] == "intermediate"
    assert result["includes_notes"] is True
    assert result["pdf_bytes"].startswith(b"%PDF")

    text = extract_pdf_text(result["pdf_bytes"])

    assert "Variables" in text
    assert_displayed_score(text, 75)
    assert "Intermediate" in text
    assert "Curriculum Overview" in text

    failed_ai.assert_called_once()

# ============================================================
# 6. RECOVERY AFTER TEMPORARY FAILURE
# ============================================================

def test_pdf_returns_to_ai_after_recovery(
    db,
    monkeypatch,
):
    mocked_ai = Mock(
        side_effect=[
            ConnectionError(
                "Temporary AI failure"
            ),
            {
                "notes": (
                    "# Recovered AI Study Notes\n\n"
                    "Python variables store values."
                ),
                "difficulty": "beginner",
            },
        ]
    )

    monkeypatch.setattr(
        pdf,
        "generate_study_notes",
        mocked_ai,
    )

    first_result = pdf.generate_learning_pdf(
        student_id="recovery_student",
        topic="Variables",
        pdf_type="notes",
        api_key=FAKE_KEY,
        db_path=db,
    )

    assert first_result["notes_mode"] == "offline"

    second_result = pdf.generate_learning_pdf(
        student_id="recovery_student",
        topic="Variables",
        pdf_type="notes",
        api_key=FAKE_KEY,
        db_path=db,
    )

    assert second_result["notes_mode"] == "AI-assisted"

    text = extract_pdf_text(
        second_result["pdf_bytes"]
    )

    assert "Recovered AI Study Notes" in text
    assert mocked_ai.call_count == 2

# ============================================================
# 7. OFFLINE STUDENT PROFILE ISOLATION
# ============================================================

def test_offline_student_profile_isolation(db):
    record_attempt(
        "offline_student_a",
        "Variables",
        90,
        db_path=db,
    )

    record_attempt(
        "offline_student_b",
        "Variables",
        40,
        db_path=db,
    )

    first = notes.generate_offline_notes(
        "offline_student_a",
        "Variables",
        db_path=db,
    )

    second = notes.generate_offline_notes(
        "offline_student_b",
        "Variables",
        db_path=db,
    )

    assert first["score"] == 90
    assert first["difficulty"] == "advanced"

    assert second["score"] == 40
    assert second["difficulty"] == "beginner"

    assert_displayed_score(first["notes"], 90)
    assert_displayed_score(second["notes"], 40)

    assert first["student_id"] != second["student_id"]