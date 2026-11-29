
"""
LearnPilot AI - Stage 10C.6C
Controlled OpenAI API failure testing.

Tests use simulated failures, fake API keys,
and temporary student databases.
"""

from unittest.mock import MagicMock

import httpx
import pytest

from openai import (
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
)

import conversational_tutor as tutor
import notes_agent as notes
import rag_graph

from student_memory import (
    initialize_memory,
    record_attempt,
    save_chat_message,
)


STUDENT = "Stage10C_Test_Student"
TOPIC = "Variables"
FAKE_KEY = "fake-test-key"


# ============================================================
# 1. TEMPORARY STUDENT DATABASE
# ============================================================

@pytest.fixture
def db(tmp_path):

    path = tmp_path / "stage10c_test.db"

    initialize_memory(db_path=path)

    return path


# ============================================================
# 2. SIMULATED API ERRORS
# ============================================================

def build_api_error(error_type):

    request = httpx.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )

    if error_type == "connection":

        return APIConnectionError(
            request=request
        )

    if error_type == "timeout":

        return APITimeoutError(
            request=request
        )

    if error_type == "rate_limit":

        response = httpx.Response(
            status_code=429,
            request=request,
        )

        return RateLimitError(
            "Simulated API rate limit",
            response=response,
            body={
                "error": {
                    "message": "Simulated rate limit"
                }
            },
        )

    raise ValueError(
        f"Unknown error type: {error_type}"
    )


# ============================================================
# 3. CONVERSATION HISTORY PRESERVATION
# ============================================================

@pytest.mark.parametrize(
    "error_type",
    ["connection", "timeout", "rate_limit"],
)
def test_tutor_failure_preserves_existing_history(
    db,
    monkeypatch,
    error_type,
):

    record_attempt(
        STUDENT,
        TOPIC,
        75,
        db_path=db,
    )

    save_chat_message(
        STUDENT,
        TOPIC,
        "user",
        "What is a Python variable?",
        db_path=db,
    )

    save_chat_message(
        STUDENT,
        TOPIC,
        "assistant",
        "A variable stores a value.",
        db_path=db,
    )

    history_before = tutor.get_tutor_history(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    profile_before = tutor.get_student_learning_level(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    assert len(history_before) == 2

    error = build_api_error(error_type)

    def failed_rag(*args, **kwargs):

        raise error

    monkeypatch.setattr(
        tutor,
        "run_rag_tutor",
        failed_rag,
    )

    with pytest.raises(type(error)):

        tutor.ask_conversational_tutor(
            STUDENT,
            TOPIC,
            "Give me another example.",
            FAKE_KEY,
            db_path=db,
        )

    history_after = tutor.get_tutor_history(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    profile_after = tutor.get_student_learning_level(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    assert history_after == history_before
    assert profile_after == profile_before

    assert profile_after["score"] == 75

    assert (
        profile_after["difficulty"]
        == "intermediate"
    )


# ============================================================
# 4. STUDY NOTES FAILURE AND OFFLINE RECOVERY
# ============================================================

@pytest.mark.parametrize(
    "error_type",
    ["connection", "timeout", "rate_limit"],
)
def test_notes_failure_then_offline_recovery(
    db,
    monkeypatch,
    error_type,
):

    record_attempt(
        STUDENT,
        TOPIC,
        75,
        db_path=db,
    )

    error = build_api_error(error_type)

    failed_calls = []

    def failed_rag(*args, **kwargs):

        failed_calls.append(True)

        raise error

    monkeypatch.setattr(
        notes,
        "run_rag_tutor",
        failed_rag,
    )

    with pytest.raises(type(error)):

        notes.generate_study_notes(
            STUDENT,
            TOPIC,
            FAKE_KEY,
            db_path=db,
        )

    assert len(failed_calls) == 1

    offline_result = notes.generate_offline_notes(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    assert offline_result["notes"]

    assert (
        offline_result["grounding"]
        == "Offline curriculum"
    )

    assert (
        offline_result["difficulty"]
        == "intermediate"
    )

    assert offline_result["score"] == 75

    assert offline_result["sources"] == []

    # Offline generation must not call RAG again.
    assert len(failed_calls) == 1


# ============================================================
# 5. RAG GRAPH API FAILURE
# ============================================================

@pytest.mark.parametrize(
    "error_type",
    ["connection", "timeout", "rate_limit"],
)
def test_rag_graph_api_failure(
    monkeypatch,
    error_type,
):

    error = build_api_error(error_type)

    fake_client = MagicMock()

    fake_client.responses.create.side_effect = error

    monkeypatch.setattr(
        rag_graph,
        "OpenAI",
        lambda *args, **kwargs: fake_client,
    )

    monkeypatch.setattr(
        rag_graph,
        "retrieve_documents",
        lambda *args, **kwargs: [],
    )

    with pytest.raises(type(error)):

        rag_graph.run_rag_tutor(
            question="Explain variables.",
            topic=TOPIC,
            level="beginner",
            lesson="Variables store values.",
            api_key=FAKE_KEY,
        )

    fake_client.responses.create.assert_called_once()


# ============================================================
# 6. SUCCESSFUL RECOVERY AFTER FAILURE
# ============================================================

def test_tutor_recovers_after_api_failure(
    db,
    monkeypatch,
):

    call_count = []

    def simulated_rag(*args, **kwargs):

        call_count.append(True)

        if len(call_count) == 1:

            raise build_api_error("connection")

        return (
            "A Python variable stores a value.",
            [],
        )

    monkeypatch.setattr(
        tutor,
        "run_rag_tutor",
        simulated_rag,
    )

    # First request fails.

    with pytest.raises(APIConnectionError):

        tutor.ask_conversational_tutor(
            STUDENT,
            TOPIC,
            "Explain variables.",
            FAKE_KEY,
            db_path=db,
        )

    failed_history = tutor.get_tutor_history(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    assert len(failed_history) == 0

    # Second request succeeds.

    result = tutor.ask_conversational_tutor(
        STUDENT,
        TOPIC,
        "Explain variables.",
        FAKE_KEY,
        db_path=db,
    )

    assert result["answer"]

    assert (
        result["grounding"]
        == "Built-in curriculum"
    )

    recovered_history = tutor.get_tutor_history(
        STUDENT,
        TOPIC,
        db_path=db,
    )

    assert len(recovered_history) == 2
    assert len(call_count) == 2
