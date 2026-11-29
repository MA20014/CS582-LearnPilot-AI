
"""Tests for adaptive learning decisions."""

from agent import decide
from graph import run_learning_agent


def test_reteach():
    result = decide("Loops", 30)

    assert result["action"] == "reteach"
    assert result["difficulty"] == "beginner"


def test_practice():
    result = decide("Loops", 65)

    assert result["action"] == "practice"
    assert result["difficulty"] == "intermediate"


def test_advance():
    result = decide("Loops", 100)

    assert result["action"] == "advance"
    assert result["difficulty"] == "advanced"


def test_graph_workflow():
    result = run_learning_agent(
        "student_001",
        "Variables",
        90,
    )

    assert result["next_action"] == "advance"
    assert result["difficulty"] == "advanced"
    assert result["quiz_score"] == 90
