
"""
Automated tests for the LearnPilot AI
Adaptive Quiz Agent.
"""

import pytest

from curriculum import get_topics

from adaptive_quiz import (
    QUESTION_BANK,
    DIFFICULTIES,
    get_available_questions,
    get_question_count,
    generate_adaptive_quiz,
    evaluate_quiz,
    submit_adaptive_quiz,
    build_quiz_feedback,
)

from student_memory import (
    initialize_memory,
    record_attempt,
    get_latest_attempt,
    get_previous_mistakes,
    get_attempt_history,
)


@pytest.fixture
def db(tmp_path):

    path = tmp_path / "adaptive_quiz_test.db"

    initialize_memory(path)

    return path


@pytest.fixture
def beginner_quiz(db):

    return generate_adaptive_quiz(
        student_id="student_001",
        topic="Variables",
        db_path=db,
        seed=42,
    )


def correct_answers(quiz):

    return [
        item["correct_answer"]
        for item in quiz["questions"]
    ]


def wrong_answers(quiz):

    return [
        next(
            option
            for option in item["options"]
            if option != item["correct_answer"]
        )
        for item in quiz["questions"]
    ]


def test_module_coverage():

    assert set(QUESTION_BANK) == set(get_topics())


def test_difficulty_coverage():

    for levels in QUESTION_BANK.values():

        assert set(levels) == set(DIFFICULTIES)


def test_question_count():

    assert get_question_count() == 90


def test_question_structure():

    required_fields = {
        "question",
        "options",
        "correct_answer",
        "explanation",
        "concept",
    }

    for levels in QUESTION_BANK.values():

        for questions in levels.values():

            for item in questions:

                assert required_fields.issubset(item)

                assert len(item["options"]) == 4

                assert len(set(item["options"])) == 4

                assert (
                    item["correct_answer"]
                    in item["options"]
                )

                assert item["concept"]
                assert item["explanation"]


def test_question_copy():

    first = get_available_questions(
        "Variables",
        "beginner",
    )

    first[0]["question"] = "Changed question"

    second = get_available_questions(
        "Variables",
        "beginner",
    )

    assert (
        second[0]["question"]
        != "Changed question"
    )


def test_new_student_beginner(beginner_quiz):

    assert beginner_quiz["difficulty"] == "beginner"

    assert beginner_quiz["question_count"] == 2


@pytest.mark.parametrize(
    "score, expected",
    [
        (0, "beginner"),
        (40, "beginner"),
        (60, "intermediate"),
        (75, "intermediate"),
        (90, "advanced"),
        (100, "advanced"),
    ],
)
def test_adaptive_difficulty(db, score, expected):

    record_attempt(
        "student_001",
        "Variables",
        score,
        db_path=db,
    )

    quiz = generate_adaptive_quiz(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert quiz["difficulty"] == expected


def test_manual_difficulty(db):

    quiz = generate_adaptive_quiz(
        "student_001",
        "Variables",
        difficulty="advanced",
        db_path=db,
    )

    assert quiz["difficulty"] == "advanced"


def test_weak_concept_priority(db):

    record_attempt(
        "student_001",
        "Variables",
        0,
        answers=[
            {
                "question": "Which operator assigns a value?",
                "student_answer": ">",
                "correct_answer": "=",
                "concept": "Variable assignment",
                "explanation": "Use = for assignment.",
            }
        ],
        db_path=db,
    )

    quiz = generate_adaptive_quiz(
        "student_001",
        "Variables",
        num_questions=1,
        db_path=db,
        seed=42,
    )

    assert (
        quiz["questions"][0]["concept"]
        == "Variable assignment"
    )


def test_full_score(beginner_quiz):

    result = evaluate_quiz(
        beginner_quiz,
        correct_answers(beginner_quiz),
    )

    assert result["score"] == 100
    assert result["correct_count"] == 2
    assert result["incorrect_count"] == 0
    assert result["mistakes"] == []


def test_zero_score(beginner_quiz):

    result = evaluate_quiz(
        beginner_quiz,
        wrong_answers(beginner_quiz),
    )

    assert result["score"] == 0
    assert result["correct_count"] == 0
    assert len(result["mistakes"]) == 2


def test_partial_score(beginner_quiz):

    answers = correct_answers(beginner_quiz)

    answers[0] = wrong_answers(beginner_quiz)[0]

    result = evaluate_quiz(
        beginner_quiz,
        answers,
    )

    assert result["score"] == 50
    assert result["correct_count"] == 1
    assert result["incorrect_count"] == 1


def test_missing_answers(beginner_quiz):

    with pytest.raises(ValueError):

        evaluate_quiz(
            beginner_quiz,
            [],
        )


def test_invalid_answer(beginner_quiz):

    with pytest.raises(ValueError):

        evaluate_quiz(
            beginner_quiz,
            ["Invalid answer", "Invalid answer"],
        )


def test_invalid_topic(db):

    with pytest.raises(ValueError):

        generate_adaptive_quiz(
            "student_001",
            "Unknown Topic",
            db_path=db,
        )


def test_invalid_difficulty(db):

    with pytest.raises(ValueError):

        generate_adaptive_quiz(
            "student_001",
            "Variables",
            difficulty="expert",
            db_path=db,
        )


@pytest.mark.parametrize(
    "count",
    [0, -1, 6, 1.5],
)
def test_invalid_question_count(db, count):

    with pytest.raises(ValueError):

        generate_adaptive_quiz(
            "student_001",
            "Variables",
            num_questions=count,
            db_path=db,
        )


def test_submit_and_save(db, beginner_quiz):

    result = submit_adaptive_quiz(
        beginner_quiz,
        correct_answers(beginner_quiz),
        db_path=db,
    )

    latest = get_latest_attempt(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["score"] == 100

    assert latest["score"] == 100

    assert result["next_difficulty"] == "advanced"

    assert result["recommended_action"] == "advance"


def test_submit_mistakes(db, beginner_quiz):

    result = submit_adaptive_quiz(
        beginner_quiz,
        wrong_answers(beginner_quiz),
        db_path=db,
    )

    mistakes = get_previous_mistakes(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert result["score"] == 0
    assert result["recommended_action"] == "reteach"
    assert len(mistakes) == 2


def test_practice_quiz(db, beginner_quiz):

    submit_adaptive_quiz(
        beginner_quiz,
        correct_answers(beginner_quiz),
        kind="practice",
        db_path=db,
    )

    history = get_attempt_history(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert history[0]["kind"] == "practice"


def test_feedback(beginner_quiz):

    result = evaluate_quiz(
        beginner_quiz,
        wrong_answers(beginner_quiz),
    )

    feedback = build_quiz_feedback(result)

    assert "Personalized Assessment Feedback" in feedback

    assert "Correct answer" in feedback

    assert "Explanation" in feedback


def test_student_isolation(db):

    record_attempt(
        "student_001",
        "Variables",
        100,
        db_path=db,
    )

    first = generate_adaptive_quiz(
        "student_001",
        "Variables",
        db_path=db,
    )

    second = generate_adaptive_quiz(
        "student_002",
        "Variables",
        db_path=db,
    )

    assert first["difficulty"] == "advanced"
    assert second["difficulty"] == "beginner"


def test_complete_adaptive_cycle(db):

    # First assessment: all incorrect.

    first = generate_adaptive_quiz(
        "student_001",
        "Variables",
        db_path=db,
    )

    first_result = submit_adaptive_quiz(
        first,
        wrong_answers(first),
        db_path=db,
    )

    assert first_result["score"] == 0
    assert first_result["next_difficulty"] == "beginner"

    # Second assessment: all correct.

    second = generate_adaptive_quiz(
        "student_001",
        "Variables",
        db_path=db,
    )

    second_result = submit_adaptive_quiz(
        second,
        correct_answers(second),
        db_path=db,
    )

    assert second_result["score"] == 100
    assert second_result["next_difficulty"] == "advanced"

    # Third assessment: verify advanced questions.

    third = generate_adaptive_quiz(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert third["difficulty"] == "advanced"

    assert all(
        item["difficulty"] == "advanced"
        for item in third["questions"]
    )

    history = get_attempt_history(
        "student_001",
        "Variables",
        db_path=db,
    )

    assert len(history) == 2
