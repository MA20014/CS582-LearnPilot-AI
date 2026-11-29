
"""
LearnPilot AI - Extended LangGraph Tests
CS582 Artificial Intelligence

Six additional tests for the adaptive learning workflow.
"""

import pytest

from graph import run_learning_agent, learning_graph


def test_reteach_workflow():
    """Test low-score student recommendation."""

    result = run_learning_agent(
        "student_001",
        "Python Loops",
        40
    )

    assert result["next_action"] in ("reteach", "relearn")
    assert result["recommendation"]
    assert result["quiz_score"] == 40


def test_practice_workflow():
    """Test medium-score student recommendation."""

    result = run_learning_agent(
        "student_002",
        "Python Variables",
        65
    )

    assert result["next_action"] == "practice"
    assert result["recommendation"]
    assert result["quiz_score"] == 65


def test_advance_workflow():
    """Test high-score student recommendation."""

    result = run_learning_agent(
        "student_003",
        "Python Functions",
        95
    )

    assert result["next_action"] == "advance"
    assert result["recommendation"]
    assert result["quiz_score"] == 95


def test_student_information():
    """Verify student data is preserved."""

    result = run_learning_agent(
        "student_004",
        "Python Lists",
        75
    )

    assert result["student_id"] == "student_004"
    assert result["topic"] == "Python Lists"
    assert result["quiz_score"] == 75


def test_invalid_quiz_score():
    """Verify invalid scores are rejected."""

    with pytest.raises(ValueError):
        run_learning_agent(
            "student_005",
            "Python Loops",
            150
        )


def test_langgraph_compilation():
    """Verify LangGraph workflow compiled."""

    assert learning_graph is not None
    assert callable(learning_graph.invoke)
