
"""
LearnPilot AI - Stage 10C.6D

Controlled ChromaDB retrieval failure testing.

All OpenAI generation calls are mocked.
No production ChromaDB collection is intentionally modified.
Student data tests use temporary SQLite databases.
"""

from unittest.mock import MagicMock

import pytest

import rag_graph
import conversational_tutor as tutor
import notes_agent as notes

from student_memory import (
    initialize_memory,
    record_attempt,
)


STUDENT = "Stage10C_Retrieval_Test"
TOPIC = "Variables"
FAKE_KEY = "fake-test-key"

LESSON = (
    "Python variables store values. "
    "Example: age = 20."
)

ANSWER = (
    "A Python variable stores a value. "
    "For example, age = 20."
)


# ============================================================
# 1. TEMPORARY DATABASE
# ============================================================

@pytest.fixture
def db(tmp_path):

    path = tmp_path / "retrieval_failure_test.db"

    initialize_memory(db_path=path)

    return path


# ============================================================
# 2. MOCK OPENAI CLIENT
# ============================================================

@pytest.fixture
def fake_openai(monkeypatch):

    fake_response = MagicMock()
    fake_response.output_text = ANSWER

    fake_client = MagicMock()

    fake_client.responses.create.return_value = (
        fake_response
    )

    monkeypatch.setattr(
        rag_graph,
        "OpenAI",
        lambda *args, **kwargs: fake_client,
    )

    return fake_client


# ============================================================
# 3. EMPTY RETRIEVAL RESULTS
# ============================================================

def test_empty_retrieval_uses_curriculum(
    monkeypatch,
    fake_openai,
):

    retrieval = MagicMock(return_value=[])

    monkeypatch.setattr(
        rag_graph,
        "retrieve_documents",
        retrieval,
    )

    answer, sources = rag_graph.run_rag_tutor(
        question="Explain Python variables.",
        topic=TOPIC,
        level="beginner",
        lesson=LESSON,
        api_key=FAKE_KEY,
    )

    assert answer.strip()
    assert sources == []

    retrieval.assert_called_once()

    fake_openai.responses.create.assert_called_once()

    request = str(
        fake_openai.responses.create.call_args
    )

    assert LESSON in request


# ============================================================
# 4. RETRIEVAL EXCEPTION FALLBACK
# ============================================================

@pytest.mark.parametrize(
    "error",
    [
        RuntimeError(
            "Simulated ChromaDB unavailable"
        ),
        ConnectionError(
            "Simulated retrieval connection failure"
        ),
        TimeoutError(
            "Simulated retrieval timeout"
        ),
    ],
    ids=[
        "chromadb_unavailable",
        "connection_failure",
        "retrieval_timeout",
    ],
)
def test_retrieval_exception_uses_curriculum(
    monkeypatch,
    fake_openai,
    error,
):

    retrieval = MagicMock(side_effect=error)

    monkeypatch.setattr(
        rag_graph,
        "retrieve_documents",
        retrieval,
    )

    answer, sources = rag_graph.run_rag_tutor(
        question="Explain variables.",
        topic=TOPIC,
        level="beginner",
        lesson=LESSON,
        api_key=FAKE_KEY,
    )

    assert answer.strip()
    assert sources == []

    retrieval.assert_called_once()

    fake_openai.responses.create.assert_called_once()

    request = str(
        fake_openai.responses.create.call_args
    )

    assert LESSON in request


# ============================================================
# 5. CONVERSATIONAL TUTOR FALLBACK
# ============================================================

def test_tutor_curriculum_fallback_preserves_profile(
    db,
    monkeypatch,
):

    record_attempt(
        STUDENT,
        TOPIC,
        75,
        db_path=db,
    )

    profile_before = tutor.get_student_learning_level(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    def mock_rag(*args, **kwargs):

        return ANSWER, []

    monkeypatch.setattr(
        tutor,
        "run_rag_tutor",
        mock_rag,
    )

    result = tutor.ask_conversational_tutor(
        STUDENT,
        TOPIC,
        "Explain variables.",
        FAKE_KEY,
        db_path=db,
    )

    assert result["answer"].strip()

    assert (
        result["grounding"]
        == "Built-in curriculum"
    )

    assert result["sources"] == []

    assert result["difficulty"] == "intermediate"

    profile_after = tutor.get_student_learning_level(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    assert profile_after == profile_before

    history = tutor.get_tutor_history(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    assert len(history) == 2


# ============================================================
# 6. STUDY NOTES CURRICULUM FALLBACK
# ============================================================

def test_notes_curriculum_fallback_preserves_profile(
    db,
    monkeypatch,
):

    record_attempt(
        STUDENT,
        TOPIC,
        75,
        db_path=db,
    )

    def mock_rag(*args, **kwargs):

        return (
            "# Python Variables\n\n"
            "Variables store values.\n\n"
            "Example: age = 20.",
            [],
        )

    monkeypatch.setattr(
        notes,
        "run_rag_tutor",
        mock_rag,
    )

    result = notes.generate_study_notes(
        STUDENT,
        TOPIC,
        FAKE_KEY,
        db_path=db,
    )

    assert result["notes"].strip()

    assert (
        result["grounding"]
        == "Built-in curriculum"
    )

    assert result["sources"] == []
    assert result["difficulty"] == "intermediate"

    profile = notes.build_notes_profile(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    assert profile["score"] == 75


# ============================================================
# 7. RECOVERY AFTER RETRIEVAL FAILURE
# ============================================================

def test_retrieval_recovers_after_failure(
    monkeypatch,
    fake_openai,
):

    recovered_sources = [
        {
            "text": "Python variables store values.",
            "source": "variables.txt",
            "chunk": 1,
            "distance": 0.1,
        }
    ]

    retrieval = MagicMock(
        side_effect=[
            RuntimeError(
                "Simulated ChromaDB unavailable"
            ),
            recovered_sources,
        ]
    )

    monkeypatch.setattr(
        rag_graph,
        "retrieve_documents",
        retrieval,
    )

    # First request: retrieval failure.

    first_answer, first_sources = (
        rag_graph.run_rag_tutor(
            question="Explain variables.",
            topic=TOPIC,
            level="beginner",
            lesson=LESSON,
            api_key=FAKE_KEY,
        )
    )

    assert first_answer.strip()
    assert first_sources == []

    # Second request: retrieval restored.

    second_answer, second_sources = (
        rag_graph.run_rag_tutor(
            question="Give me a variable example.",
            topic=TOPIC,
            level="beginner",
            lesson=LESSON,
            api_key=FAKE_KEY,
        )
    )

    assert second_answer.strip()
    assert len(second_sources) == 1

    assert (
        second_sources[0]["source"]
        == "variables.txt"
    )

    assert retrieval.call_count == 2

    assert (
        fake_openai.responses.create.call_count
        == 2
    )
