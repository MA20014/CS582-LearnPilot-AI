
"""Automated tests for the LearnPilot AI curriculum."""

import pytest

from curriculum import (
    SUBJECT,
    CURRICULUM,
    DIFFICULTIES,
    get_topics,
    get_module,
    get_learning_objectives,
    get_prerequisites,
    get_next_topic,
    get_example,
    get_curriculum_context,
)


def test_subject():
    assert SUBJECT == "Python Programming Fundamentals"


def test_module_count():
    assert len(get_topics()) == 6


def test_difficulty_levels():
    assert DIFFICULTIES == (
        "beginner",
        "intermediate",
        "advanced",
    )


def test_all_modules_have_objectives():
    for topic in get_topics():
        for difficulty in DIFFICULTIES:
            objectives = get_learning_objectives(
                topic,
                difficulty,
            )

            assert len(objectives) > 0


def test_module_information():
    module = get_module("Variables")

    assert module["id"] == 1
    assert "description" in module
    assert "levels" in module


def test_invalid_topic():
    with pytest.raises(ValueError):
        get_module("Unknown Topic")


def test_invalid_difficulty():
    with pytest.raises(ValueError):
        get_learning_objectives(
            "Variables",
            "expert",
        )


def test_next_topic():
    assert get_next_topic("Variables") == "Data Types"


def test_final_topic():
    assert get_next_topic(
        "Lists and Dictionaries"
    ) is None


def test_prerequisites():
    assert "Variables" in get_prerequisites("Loops")


def test_code_examples():
    for topic in CURRICULUM:
        example = get_example(topic)

        assert isinstance(example, str)
        assert len(example) > 0

        compile(example, "<example>", "exec")


def test_curriculum_context():
    context = get_curriculum_context(
        "Variables",
        "advanced",
    )

    assert "Variables" in context
    assert "advanced" in context
    assert "Object references" in context
    assert "Learning objectives" in context
