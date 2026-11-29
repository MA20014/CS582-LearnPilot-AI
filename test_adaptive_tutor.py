
"""Tests for the adaptive LearnPilot tutoring integration."""

import pytest
import adaptive_tutor


@pytest.mark.parametrize(
    "score,action,level",
    [
        (0, "reteach", "beginner"),
        (40, "reteach", "beginner"),
        (60, "practice", "intermediate"),
        (75, "practice", "intermediate"),
        (90, "advance", "advanced"),
        (100, "advance", "advanced"),
    ],
)
def test_learning_decisions(score, action, level):
    result = adaptive_tutor.get_learning_decision(
        "Test Student", "Variables", score
    )

    assert result["action"] == action
    assert result["difficulty"].lower() == level
    assert result["score"] == score


@pytest.mark.parametrize("score", [-1, 101])
def test_invalid_scores(score):
    with pytest.raises(ValueError):
        adaptive_tutor.get_learning_decision(
            "Test Student", "Variables", score
        )


def test_beginner_prompt():
    decision = {
        "topic": "Variables",
        "action": "reteach",
    }

    prompt = adaptive_tutor.build_learning_prompt(decision)

    assert "beginning" in prompt.lower()
    assert "Variables" in prompt


def test_intermediate_prompt():
    decision = {
        "topic": "Loops",
        "action": "practice",
    }

    prompt = adaptive_tutor.build_learning_prompt(decision)

    assert "intermediate" in prompt.lower()


def test_advanced_prompt():
    decision = {
        "topic": "Functions",
        "action": "advance",
    }

    prompt = adaptive_tutor.build_learning_prompt(decision)

    assert "challenging" in prompt.lower()


def test_adaptive_rag_integration(monkeypatch):
    """Mock the OpenAI/RAG call to avoid API charges."""

    def fake_tutor(**kwargs):
        return (
            "Python variables store references to values.",
            [
                {
                    "source": "python_notes.pdf",
                    "chunk": 1,
                    "text": "Variables are assigned using =.",
                }
            ],
        )

    monkeypatch.setattr(
        adaptive_tutor, "run_rag_tutor", fake_tutor
    )

    result = adaptive_tutor.generate_adaptive_lesson(
        student="Test Student",
        topic="Variables",
        score=20,
        lesson="Variables use assignment.",
        api_key="fake-test-key",
    )

    assert result["action"] == "reteach"
    assert result["grounding"] == "ChromaDB RAG"
    assert len(result["sources"]) == 1


def test_missing_api_key():
    with pytest.raises(ValueError):
        adaptive_tutor.generate_adaptive_lesson(
            student="Test Student",
            topic="Variables",
            score=20,
            lesson="Variables use assignment.",
            api_key="",
        )


def test_adaptive_tutor_focused_retrieval(monkeypatch):
    """Verify that the Adaptive Tutor sends a focused RAG query."""

    calls = []

    def fake_tutor(*args, **kwargs):
        calls.append(kwargs)

        return (
            "Here is your adaptive explanation.",
            [
                {
                    "source": "01_python_variables.txt",
                    "chunk": 1,
                    "text": "Variables store values in Python.",
                }
            ],
        )

    monkeypatch.setattr(
        adaptive_tutor,
        "run_rag_tutor",
        fake_tutor,
    )

    result = adaptive_tutor.generate_adaptive_lesson(
        student="Stage9_Test_Student",
        topic="Variables",
        score=20,
        lesson="Variables use assignment.",
        api_key="fake-test-key",
    )

    assert result["action"] == "reteach"
    assert result["grounding"] == "ChromaDB RAG"
    assert len(result["sources"]) == 1

    assert len(calls) == 1

    retrieval_query = calls[0]["retrieval_query"]

    assert isinstance(retrieval_query, str)
    assert retrieval_query.strip()
    assert "variables" in retrieval_query.lower()

    assert calls[0]["topic"] == "Variables"
    assert calls[0]["level"] == "beginner"