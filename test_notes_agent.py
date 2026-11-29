
"""
Automated tests for the LearnPilot AI 2.0
Personalized Study Notes Agent.

AI generation is mocked to avoid API charges.
"""

import pytest

import notes_agent as notes

from student_memory import (
    initialize_memory,
    record_attempt,
)


# ============================================================
# 1. TEST FIXTURES
# ============================================================

@pytest.fixture
def db(tmp_path):

    path = tmp_path / "test_notes.db"

    initialize_memory(db_path=path)

    return path


@pytest.fixture
def fake_rag(monkeypatch):

    calls = []

    def mock_rag(
        question,
        topic,
        level,
        lesson,
        api_key,
        model="gpt-4.1-mini",
        retrieval_query=None,
    ):

        calls.append({
            "question": question,
            "topic": topic,
            "level": level,
            "lesson": lesson,
            "model": model,
            "retrieval_query": retrieval_query,
        })

        return (
            "# Python Study Notes\n\n"
            "## Learning Objectives\n\n"
            "Understand Python fundamentals.\n\n"
            "## Python Example\n\n"
            "```python\n"
            "x = 10\n"
            "print(x)\n"
            "```",
            [
                {
                    "source": "python_notes.txt",
                    "text": "Python fundamentals",
                }
            ],
        )

    monkeypatch.setattr(
        notes,
        "run_rag_tutor",
        mock_rag,
    )

    return calls


# ============================================================
# 2. VALIDATION TESTS
# ============================================================

def test_valid_request():

    assert notes.validate_notes_request(
        "student_001",
        "Variables",
    ) is True


@pytest.mark.parametrize(
    "student_id",
    ["", "   ", None],
)
def test_invalid_student(student_id):

    with pytest.raises(ValueError):

        notes.validate_notes_request(
            student_id,
            "Variables",
        )


def test_invalid_topic():

    with pytest.raises(ValueError):

        notes.validate_notes_request(
            "student_001",
            "Invalid Topic",
        )


def test_invalid_note_type():

    with pytest.raises(ValueError):

        notes.validate_notes_request(
            "student_001",
            "Variables",
            note_type="invalid",
        )


def test_invalid_difficulty():

    with pytest.raises(ValueError):

        notes.validate_notes_request(
            "student_001",
            "Variables",
            difficulty="expert",
        )


# ============================================================
# 3. ADAPTIVE PROFILE TESTS
# ============================================================

def test_new_student_profile(db):

    profile = notes.build_notes_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert profile["difficulty"] == "beginner"
    assert profile["score"] is None
    assert profile["action"] == "assess"


@pytest.mark.parametrize(
    "score,level,action",
    [
        (0, "beginner", "reteach"),
        (40, "beginner", "reteach"),
        (60, "intermediate", "practice"),
        (75, "intermediate", "practice"),
        (90, "advanced", "advance"),
        (100, "advanced", "advance"),
    ],
)
def test_adaptive_profile(
    db,
    score,
    level,
    action,
):

    record_attempt(
        "student_001",
        "Variables",
        score,
        db_path=db,
    )

    profile = notes.build_notes_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert profile["difficulty"] == level
    assert profile["score"] == score
    assert profile["action"] == action


def test_manual_difficulty(db):

    record_attempt(
        "student_001",
        "Variables",
        40,
        db_path=db,
    )

    profile = notes.build_notes_profile(
        "student_001",
        "Variables",
        difficulty="advanced",
        db_path=db,
    )

    assert profile["difficulty"] == "advanced"

    assert (
        profile["recommended_difficulty"]
        == "beginner"
    )


def test_curriculum_profile(db):

    profile = notes.build_notes_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert profile["objectives"]
    assert profile["curriculum_context"]
    assert profile["example"]


def test_student_isolation(db):

    record_attempt(
        "student_001",
        "Variables",
        90,
        db_path=db,
    )

    record_attempt(
        "student_002",
        "Variables",
        40,
        db_path=db,
    )

    first = notes.build_notes_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    second = notes.build_notes_profile(
        "student_002",
        "Variables",
        db_path=db,
    )

    assert first["difficulty"] == "advanced"
    assert second["difficulty"] == "beginner"


# ============================================================
# 4. PROMPT TESTS
# ============================================================

@pytest.mark.parametrize(
    "note_type",
    [
        "detailed",
        "summary",
        "exam",
        "cheatsheet",
        "practice",
    ],
)
def test_note_formats(db, note_type):

    profile = notes.build_notes_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    prompt = notes.build_notes_prompt(
        profile,
        note_type,
    )

    assert notes.NOTE_TYPES[note_type] in prompt
    assert "Variables" in prompt
    assert "beginner" in prompt


def test_personalized_prompt(db):

    record_attempt(
        "student_001",
        "Variables",
        40,
        db_path=db,
    )

    profile = notes.build_notes_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    profile["weak_concepts"] = [
        "Variable naming rules"
    ]

    profile["mistakes"] = [
        "Invalid variable name"
    ]

    prompt = notes.build_notes_prompt(
        profile
    )

    assert "40" in prompt
    assert "Variable naming rules" in prompt
    assert "Invalid variable name" in prompt


def test_invalid_prompt_type(db):

    profile = notes.build_notes_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    with pytest.raises(ValueError):

        notes.build_notes_prompt(
            profile,
            "invalid",
        )


# ============================================================
# 5. AI NOTES GENERATION TESTS
# ============================================================

def test_generate_notes(db, fake_rag):

    result = notes.generate_study_notes(
        "student_001",
        "Variables",
        "test-key",
        db_path=db,
    )

    assert result["topic"] == "Variables"
    assert result["difficulty"] == "beginner"
    assert result["note_type"] == "detailed"
    assert result["grounding"] == "ChromaDB RAG"
    assert result["notes"]
    assert len(result["sources"]) == 1
    assert len(fake_rag) == 1
    
    retrieval_query = fake_rag[0]["retrieval_query"]

    assert isinstance(retrieval_query, str)
    assert retrieval_query.strip()
    assert "python" in retrieval_query.lower()
    assert "variables" in retrieval_query.lower()
    assert "examples" in retrieval_query.lower()
    assert "common mistakes" in retrieval_query.lower()
    assert "practice exercises" in retrieval_query.lower()


def test_adaptive_generation(db, fake_rag):

    record_attempt(
        "student_001",
        "Variables",
        90,
        db_path=db,
    )

    result = notes.generate_study_notes(
        "student_001",
        "Variables",
        "test-key",
        db_path=db,
    )

    assert result["difficulty"] == "advanced"
    assert fake_rag[0]["level"] == "advanced"


def test_generation_note_type(db, fake_rag):

    result = notes.generate_study_notes(
        "student_001",
        "Variables",
        "test-key",
        note_type="exam",
        db_path=db,
    )

    assert result["note_type"] == "exam"

    assert (
        notes.NOTE_TYPES["exam"]
        in fake_rag[0]["question"]
    )


def test_missing_api_key(db):

    with pytest.raises(ValueError):

        notes.generate_study_notes(
            "student_001",
            "Variables",
            "",
            db_path=db,
        )


def test_empty_response(db, monkeypatch):

    def mock_rag(**kwargs):

        return "", []

    monkeypatch.setattr(
        notes,
        "run_rag_tutor",
        mock_rag,
    )

    with pytest.raises(RuntimeError):

        notes.generate_study_notes(
            "student_001",
            "Variables",
            "test-key",
            db_path=db,
        )


def test_api_failure(db, monkeypatch):

    def mock_rag(**kwargs):

        raise RuntimeError(
            "Simulated API failure"
        )

    monkeypatch.setattr(
        notes,
        "run_rag_tutor",
        mock_rag,
    )

    with pytest.raises(RuntimeError):

        notes.generate_study_notes(
            "student_001",
            "Variables",
            "test-key",
            db_path=db,
        )


def test_curriculum_fallback(db, monkeypatch):

    def mock_rag(**kwargs):

        return "Curriculum study notes.", []

    monkeypatch.setattr(
        notes,
        "run_rag_tutor",
        mock_rag,
    )

    result = notes.generate_study_notes(
        "student_001",
        "Variables",
        "test-key",
        db_path=db,
    )

    assert result["sources"] == []

    assert (
        result["grounding"]
        == "Built-in curriculum"
    )


# ============================================================
# 6. OFFLINE NOTES TESTS
# ============================================================

def test_offline_notes(db):

    result = notes.generate_offline_notes(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["note_type"] == "offline"
    assert result["grounding"] == "Offline curriculum"
    assert "Variables" in result["notes"]
    assert "Learning Objectives" in result["notes"]
    assert result["sources"] == []


def test_offline_adaptive_notes(db):

    record_attempt(
        "student_001",
        "Variables",
        75,
        db_path=db,
    )

    result = notes.generate_offline_notes(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["difficulty"] == "intermediate"
    assert result["score"] == 75


def test_offline_without_api(db, monkeypatch):

    def forbidden_api(**kwargs):

        pytest.fail(
            "Offline notes must not call OpenAI."
        )

    monkeypatch.setattr(
        notes,
        "run_rag_tutor",
        forbidden_api,
    )

    result = notes.generate_offline_notes(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["notes"]


# ============================================================
# 7. MARKDOWN EXPORT TESTS
# ============================================================

def test_markdown_export(db):

    result = notes.generate_offline_notes(
        "student_001",
        "Variables",
        db_path=db,
    )

    exported = notes.export_notes_markdown(
        result
    )

    assert exported["filename"].endswith(".md")

    assert (
        exported["filename"]
        == "learnpilot_variables_beginner_offline.md"
    )

    assert "LearnPilot AI 2.0" in exported["content"]
    assert exported["mime"] == "text/markdown"


def test_export_preserves_content(db, fake_rag):

    result = notes.generate_study_notes(
        "student_001",
        "Variables",
        "test-key",
        db_path=db,
    )

    exported = notes.export_notes_markdown(
        result
    )

    assert result["notes"] in exported["content"]
    assert "```python" in exported["content"]


def test_invalid_export():

    with pytest.raises(ValueError):

        notes.export_notes_markdown(None)


def test_empty_export():

    with pytest.raises(ValueError):

        notes.export_notes_markdown({
            "notes": ""
        })


# ============================================================
# 8. NOTE FORMAT TESTS
# ============================================================

def test_available_note_types():

    available = notes.get_note_types()

    assert len(available) == 5

    assert "detailed" in available
    assert "summary" in available
    assert "exam" in available
    assert "cheatsheet" in available
    assert "practice" in available


@pytest.mark.parametrize(
    "note_type",
    [
        "detailed",
        "summary",
        "exam",
        "cheatsheet",
        "practice",
    ],
)
def test_note_description(note_type):

    description = notes.get_note_type_description(
        note_type
    )

    assert isinstance(description, str)
    assert len(description) > 10


def test_invalid_description():

    with pytest.raises(ValueError):

        notes.get_note_type_description(
            "invalid"
        )
