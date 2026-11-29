
"""
Automated tests for the LearnPilot AI 2.0
Conversational Tutor Agent.

OpenAI/RAG generation is mocked so that these tests
do not consume API credits.
"""

import pytest

import conversational_tutor as tutor

from student_memory import (
    initialize_memory,
    record_attempt,
    save_chat_message,
)


# ============================================================
# 1. TEST FIXTURES
# ============================================================

@pytest.fixture
def db(tmp_path):
    """Create an isolated temporary student database."""

    path = tmp_path / "test_conversation.db"

    initialize_memory(db_path=path)

    return path


@pytest.fixture
def fake_rag(monkeypatch):
    """Mock the RAG tutor without calling OpenAI."""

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
            "api_key": api_key,
            "model": model,
            "retrieval_query": retrieval_query,
        })

        return (
            "Here is your personalized explanation.",
            [
                {
                    "source": "python_notes.txt",
                    "text": "Python learning material",
                }
            ],
        )

    monkeypatch.setattr(
        tutor,
        "run_rag_tutor",
        mock_rag,
    )

    return calls


# ============================================================
# 2. VALIDATION TESTS
# ============================================================

def test_valid_request():

    assert tutor.validate_request(
        "student_001",
        "Variables",
        "Explain variables.",
    ) is True


@pytest.mark.parametrize(
    "student_id",
    ["", "   ", None],
)
def test_invalid_student(student_id):

    with pytest.raises(ValueError):

        tutor.validate_request(
            student_id,
            "Variables",
            "Explain variables.",
        )


def test_invalid_topic():

    with pytest.raises(ValueError):

        tutor.validate_request(
            "student_001",
            "Invalid Topic",
            "Explain this.",
        )


@pytest.mark.parametrize(
    "question",
    ["", "   ", None],
)
def test_invalid_question(question):

    with pytest.raises(ValueError):

        tutor.validate_request(
            "student_001",
            "Variables",
            question,
        )


def test_question_length():

    with pytest.raises(ValueError):

        tutor.validate_request(
            "student_001",
            "Variables",
            "a" * 4001,
        )


def test_invalid_mode():

    with pytest.raises(ValueError):

        tutor.validate_request(
            "student_001",
            "Variables",
            "Explain variables.",
            mode="invalid",
        )


# ============================================================
# 3. LEARNING LEVEL TESTS
# ============================================================

def test_new_student_level(db):

    result = tutor.get_student_learning_level(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["difficulty"] == "beginner"
    assert result["score"] is None
    assert result["action"] == "assess"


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
def test_adaptive_learning_level(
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

    result = tutor.get_student_learning_level(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["difficulty"] == level
    assert result["action"] == action
    assert result["score"] == score


# ============================================================
# 4. TEACHING STRATEGY TESTS
# ============================================================

@pytest.mark.parametrize(
    "difficulty",
    [
        "beginner",
        "intermediate",
        "advanced",
    ],
)
def test_teaching_strategy(difficulty):

    result = tutor.get_teaching_strategy(
        difficulty
    )

    assert isinstance(result, str)
    assert len(result) > 20


def test_invalid_teaching_strategy():

    with pytest.raises(ValueError):

        tutor.get_teaching_strategy(
            "expert"
        )


# ============================================================
# 5. STUDENT PROFILE TESTS
# ============================================================

def test_student_profile(db):

    record_attempt(
        "student_001",
        "Variables",
        75,
        db_path=db,
    )

    profile = tutor.build_tutor_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert profile["student_id"] == "student_001"
    assert profile["topic"] == "Variables"
    assert profile["difficulty"] == "intermediate"
    assert profile["score"] == 75

    assert "mistakes" in profile
    assert "weak_concepts" in profile
    assert "history" in profile


def test_profile_isolation(db):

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

    first = tutor.build_tutor_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    second = tutor.build_tutor_profile(
        "student_002",
        "Variables",
        db_path=db,
    )

    assert first["difficulty"] == "advanced"
    assert second["difficulty"] == "beginner"


# ============================================================
# 6. PROMPT GENERATION TESTS
# ============================================================

def test_personalized_prompt(db):

    record_attempt(
        "student_001",
        "Variables",
        40,
        db_path=db,
    )

    profile = tutor.build_tutor_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    prompt = tutor.build_conversation_prompt(
        profile,
        "Explain variable assignment.",
    )

    assert "Variables" in prompt
    assert "beginner" in prompt
    assert "40" in prompt
    assert "Explain variable assignment." in prompt


def test_prompt_with_chat_history(db):

    save_chat_message(
        "student_001",
        "Variables",
        "user",
        "What is variable assignment?",
        db_path=db,
    )

    profile = tutor.build_tutor_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    prompt = tutor.build_conversation_prompt(
        profile,
        "Can you explain that again?",
    )

    assert "What is variable assignment?" in prompt
    assert "Can you explain that again?" in prompt


@pytest.mark.parametrize(
    "mode",
    [
        "chat",
        "explain",
        "hint",
        "example",
        "practice",
        "review",
    ],
)
def test_tutor_modes(db, mode):

    profile = tutor.build_tutor_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    prompt = tutor.build_conversation_prompt(
        profile,
        "Help me understand variables.",
        mode=mode,
    )

    assert tutor.TUTOR_MODES[mode] in prompt


def test_prompt_contains_weak_concepts(db):

    profile = tutor.build_tutor_profile(
        "student_001",
        "Variables",
        db_path=db,
    )

    profile["weak_concepts"] = [
        "Variable naming rules"
    ]

    profile["mistakes"] = [
        "Used a number at the beginning of a variable name"
    ]

    prompt = tutor.build_conversation_prompt(
        profile,
        "Help me improve.",
    )

    assert "Variable naming rules" in prompt
    assert "Used a number" in prompt


# ============================================================
# 7. CONVERSATIONAL TUTOR INTEGRATION
# ============================================================

def test_conversational_response(
    db,
    fake_rag,
):

    result = tutor.ask_conversational_tutor(
        student_id="student_001",
        topic="Variables",
        question="What is a variable?",
        api_key="test-key",
        db_path=db,
    )

    assert result["student_id"] == "student_001"
    assert result["difficulty"] == "beginner"

    assert result["answer"] == (
        "Here is your personalized explanation."
    )

    assert result["grounding"] == "ChromaDB RAG"
    assert len(result["sources"]) == 1

    assert len(fake_rag) == 1
    retrieval_query = fake_rag[0]["retrieval_query"]

    assert isinstance(retrieval_query, str)
    assert retrieval_query.strip()
    assert "variables" in retrieval_query.lower()
    assert "what is a variable" in retrieval_query.lower()    


def test_adaptive_rag_level(
    db,
    fake_rag,
):

    record_attempt(
        "student_001",
        "Variables",
        90,
        db_path=db,
    )

    result = tutor.ask_conversational_tutor(
        "student_001",
        "Variables",
        "Give me a challenging example.",
        "test-key",
        db_path=db,
    )

    assert result["difficulty"] == "advanced"
    assert fake_rag[0]["level"] == "advanced"


def test_conversation_saved(
    db,
    fake_rag,
):

    tutor.ask_conversational_tutor(
        "student_001",
        "Variables",
        "Explain variable assignment.",
        "test-key",
        db_path=db,
    )

    history = tutor.get_tutor_history(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert len(history) == 2

    history_text = tutor.format_context(
        history
    )

    assert "Explain variable assignment." in history_text
    assert "personalized explanation" in history_text


def test_follow_up_conversation(
    db,
    fake_rag,
):

    tutor.ask_conversational_tutor(
        "student_001",
        "Variables",
        "What is a variable?",
        "test-key",
        db_path=db,
    )

    tutor.ask_conversational_tutor(
        "student_001",
        "Variables",
        "Can you give another example?",
        "test-key",
        db_path=db,
    )

    assert len(fake_rag) == 2

    assert (
        "What is a variable?"
        in fake_rag[1]["question"]
    )

    history = tutor.get_tutor_history(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert len(history) == 4


def test_missing_api_key(db):

    with pytest.raises(ValueError):

        tutor.ask_conversational_tutor(
            "student_001",
            "Variables",
            "Explain variables.",
            "",
            db_path=db,
        )


def test_curriculum_fallback(
    db,
    monkeypatch,
):

    def mock_rag(**kwargs):

        return "Curriculum-based explanation.", []

    monkeypatch.setattr(
        tutor,
        "run_rag_tutor",
        mock_rag,
    )

    result = tutor.ask_conversational_tutor(
        "student_001",
        "Variables",
        "Explain variables.",
        "test-key",
        db_path=db,
    )

    assert result["sources"] == []
    assert result["grounding"] == "Built-in curriculum"


def test_empty_ai_response(
    db,
    monkeypatch,
):

    def mock_rag(**kwargs):

        return "", []

    monkeypatch.setattr(
        tutor,
        "run_rag_tutor",
        mock_rag,
    )

    with pytest.raises(RuntimeError):

        tutor.ask_conversational_tutor(
            "student_001",
            "Variables",
            "Explain variables.",
            "test-key",
            db_path=db,
        )

    history = tutor.get_tutor_history(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert len(history) == 0


def test_api_failure_preserves_history(
    db,
    monkeypatch,
):

    def mock_rag(**kwargs):

        raise RuntimeError("Simulated API failure")

    monkeypatch.setattr(
        tutor,
        "run_rag_tutor",
        mock_rag,
    )

    with pytest.raises(RuntimeError):

        tutor.ask_conversational_tutor(
            "student_001",
            "Variables",
            "Explain variables.",
            "test-key",
            db_path=db,
        )

    history = tutor.get_tutor_history(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert len(history) == 0


# ============================================================
# 8. LEARNING RECOMMENDATION TESTS
# ============================================================

def test_initial_recommendation(db):

    result = tutor.get_tutor_recommendation(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["action"] == "assess"
    assert "assessment" in result["message"]


def test_reteach_recommendation(db):

    record_attempt(
        "student_001",
        "Variables",
        40,
        db_path=db,
    )

    result = tutor.get_tutor_recommendation(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["action"] == "reteach"
    assert result["recommended_topic"] == "Variables"


def test_practice_recommendation(db):

    record_attempt(
        "student_001",
        "Variables",
        75,
        db_path=db,
    )

    result = tutor.get_tutor_recommendation(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["action"] == "practice"


def test_advance_recommendation(db):

    record_attempt(
        "student_001",
        "Variables",
        100,
        db_path=db,
    )

    result = tutor.get_tutor_recommendation(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["action"] == "advance"
    assert result["recommended_topic"] == "Data Types"


# ============================================================
# 9. CONVERSATION MANAGEMENT TESTS
# ============================================================

def test_reset_conversation(
    db,
    fake_rag,
):

    tutor.ask_conversational_tutor(
        "student_001",
        "Variables",
        "Explain variables.",
        "test-key",
        db_path=db,
    )

    tutor.reset_tutor_conversation(
        "student_001",
        "Variables",
        db_path=db,
    )

    history = tutor.get_tutor_history(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert len(history) == 0


def test_conversation_student_isolation(
    db,
    fake_rag,
):

    tutor.ask_conversational_tutor(
        "student_001",
        "Variables",
        "Explain variables.",
        "test-key",
        db_path=db,
    )

    history = tutor.get_tutor_history(
        "student_002",
        "Variables",
        db_path=db,
    )

    assert len(history) == 0


def test_conversation_topic_isolation(
    db,
    fake_rag,
):

    tutor.ask_conversational_tutor(
        "student_001",
        "Variables",
        "Explain variables.",
        "test-key",
        db_path=db,
    )

    history = tutor.get_tutor_history(
        "student_001",
        "Loops",
        db_path=db,
    )

    assert len(history) == 0


# ============================================================
# 10. CHATBOT SUGGESTION TESTS
# ============================================================

@pytest.mark.parametrize(
    "difficulty",
    [
        "beginner",
        "intermediate",
        "advanced",
    ],
)
def test_suggested_questions(difficulty):

    questions = tutor.get_suggested_questions(
        "Variables",
        difficulty,
    )

    assert len(questions) == 4

    assert all(
        "Variables" in question
        for question in questions
    )


def test_invalid_suggestion_topic():

    with pytest.raises(ValueError):

        tutor.get_suggested_questions(
            "Invalid Topic"
        )


def test_invalid_suggestion_level():

    with pytest.raises(ValueError):

        tutor.get_suggested_questions(
            "Variables",
            "expert",
        )
