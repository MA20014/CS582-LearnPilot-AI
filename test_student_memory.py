
"""Tests for persistent student memory."""

import sqlite3

import pytest

from student_memory import (
    initialize_memory,
    record_attempt,
    get_attempt_history,
    get_latest_attempt,
    get_previous_mistakes,
    get_weak_concepts,
    get_student_progress,
    save_chat_message,
    get_chat_history,
    clear_chat_history,
    build_student_context,
)


@pytest.fixture
def db(tmp_path):
    """Use a temporary database for every test."""

    path = tmp_path / "test_memory.db"

    initialize_memory(path)

    return path


@pytest.fixture
def sample_answers():

    return [
        {
            "question": "Which operator assigns a value?",
            "student_answer": ">",
            "correct_answer": "=",
            "explanation": "Python uses = for assignment.",
            "concept": "Variable assignment",
        },
        {
            "question": "Which variable name is valid?",
            "student_answer": "student_name",
            "correct_answer": "student_name",
            "explanation": "Underscores are allowed.",
            "concept": "Variable naming",
        },
    ]


def test_initialize_memory(db):

    with sqlite3.connect(db) as conn:

        rows = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """).fetchall()

    names = {row[0] for row in rows}

    assert "lp2_attempts" in names
    assert "lp2_answers" in names
    assert "lp2_chat_messages" in names


def test_record_attempt(db, sample_answers):

    result = record_attempt(
        "student_001",
        "Variables",
        50,
        answers=sample_answers,
        db_path=db,
    )

    assert result["attempt_id"] > 0
    assert result["score"] == 50
    assert result["topic"] == "Variables"


def test_attempt_history(db):

    record_attempt(
        "student_001",
        "Variables",
        40,
        db_path=db,
    )

    record_attempt(
        "student_001",
        "Variables",
        90,
        db_path=db,
    )

    history = get_attempt_history(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert len(history) == 2
    assert history[0]["score"] == 90
    assert history[1]["score"] == 40


def test_latest_attempt(db):

    record_attempt(
        "student_001",
        "Loops",
        100,
        db_path=db,
    )

    latest = get_latest_attempt(
        "student_001",
        "Loops",
        db_path=db,
    )

    assert latest["score"] == 100
    assert latest["difficulty"] == "advanced"
    assert latest["action"] == "advance"


def test_previous_mistakes(db, sample_answers):

    record_attempt(
        "student_001",
        "Variables",
        50,
        answers=sample_answers,
        db_path=db,
    )

    mistakes = get_previous_mistakes(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert len(mistakes) == 1
    assert mistakes[0]["student_answer"] == ">"
    assert mistakes[0]["correct_answer"] == "="


def test_weak_concepts(db, sample_answers):

    for _ in range(2):

        record_attempt(
            "student_001",
            "Variables",
            50,
            answers=sample_answers,
            db_path=db,
        )

    weak = get_weak_concepts(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert len(weak) == 1
    assert weak[0]["concept"] == "Variable assignment"
    assert weak[0]["mistakes"] == 2
    assert weak[0]["error_rate"] == 100


def test_student_progress(db):

    for score in (40, 60, 100):

        record_attempt(
            "student_001",
            "Variables",
            score,
            db_path=db,
        )

    progress = get_student_progress(
        "student_001",
        db_path=db,
    )

    variables = next(
        item
        for item in progress
        if item["topic"] == "Variables"
    )

    assert len(progress) == 6
    assert variables["attempts"] == 3
    assert variables["latest_score"] == 100
    assert variables["best_score"] == 100
    assert variables["improvement"] == 60


def test_unassessed_topic(db):

    progress = get_student_progress(
        "new_student",
        db_path=db,
    )

    assert all(
        item["attempts"] == 0
        for item in progress
    )

    assert all(
        item["latest_score"] is None
        for item in progress
    )


def test_student_isolation(db):

    record_attempt(
        "student_001",
        "Variables",
        100,
        db_path=db,
    )

    record_attempt(
        "student_002",
        "Variables",
        40,
        db_path=db,
    )

    first = get_latest_attempt(
        "student_001",
        "Variables",
        db_path=db,
    )

    second = get_latest_attempt(
        "student_002",
        "Variables",
        db_path=db,
    )

    assert first["score"] == 100
    assert second["score"] == 40


def test_chat_history(db):

    save_chat_message(
        "student_001",
        "Loops",
        "user",
        "What is a for loop?",
        db_path=db,
    )

    save_chat_message(
        "student_001",
        "Loops",
        "assistant",
        "A for loop iterates over an iterable.",
        db_path=db,
    )

    history = get_chat_history(
        "student_001",
        "Loops",
        db_path=db,
    )

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"


def test_chat_isolation(db):

    save_chat_message(
        "student_001",
        "Variables",
        "user",
        "Explain assignment.",
        db_path=db,
    )

    assert get_chat_history(
        "student_002",
        "Variables",
        db_path=db,
    ) == []

    assert get_chat_history(
        "student_001",
        "Loops",
        db_path=db,
    ) == []


def test_clear_chat_history(db):

    save_chat_message(
        "student_001",
        "Variables",
        "user",
        "Explain variables.",
        db_path=db,
    )

    clear_chat_history(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert get_chat_history(
        "student_001",
        "Variables",
        db_path=db,
    ) == []


def test_student_context(db, sample_answers):

    record_attempt(
        "student_001",
        "Variables",
        50,
        answers=sample_answers,
        db_path=db,
    )

    context = build_student_context(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert "STUDENT LEARNING CONTEXT" in context
    assert "Variable assignment" in context
    assert "recent_mistakes" in context
    assert "50.0" in context


@pytest.mark.parametrize(
    "score",
    [-1, 101, float("nan"), float("inf")],
)
def test_invalid_score(db, score):

    with pytest.raises(ValueError):

        record_attempt(
            "student_001",
            "Variables",
            score,
            db_path=db,
        )


def test_invalid_topic(db):

    with pytest.raises(ValueError):

        record_attempt(
            "student_001",
            "Unknown Topic",
            80,
            db_path=db,
        )


def test_invalid_student(db):

    with pytest.raises(ValueError):

        record_attempt(
            "",
            "Variables",
            80,
            db_path=db,
        )


def test_invalid_chat_role(db):

    with pytest.raises(ValueError):

        save_chat_message(
            "student_001",
            "Variables",
            "system",
            "Invalid role",
            db_path=db,
        )


def test_inconsistent_score(db, sample_answers):

    with pytest.raises(ValueError):

        record_attempt(
            "student_001",
            "Variables",
            100,
            answers=sample_answers,
            db_path=db,
        )

    assert get_attempt_history(
        "student_001",
        db_path=db,
    ) == []


def test_preserve_existing_tables(db):

    with sqlite3.connect(db) as conn:

        conn.execute("""
            CREATE TABLE legacy_example (
                value TEXT
            )
        """)

        conn.execute("""
            INSERT INTO legacy_example
            VALUES ('original data')
        """)

    initialize_memory(db)

    with sqlite3.connect(db) as conn:

        result = conn.execute("""
            SELECT value FROM legacy_example
        """).fetchone()

    assert result[0] == "original data"
