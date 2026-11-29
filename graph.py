
"""
LearnPilot AI - CS582 Artificial Intelligence

Adaptive Learning Workflow Using LangGraph

Features:
1. Student performance evaluation
2. Adaptive decision making
3. Reteach recommendations
4. Practice recommendations
5. Advanced learning recommendations
6. Personalized feedback

Compatible with existing agent.py and app.py.
"""

from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from agent import decide


# ============================================================
# 1. LEARNING STATE
# ============================================================

class LearningState(TypedDict):
    student_id: str
    topic: str
    quiz_score: float
    difficulty: str
    next_action: str
    reason: str
    recommendation: str


# ============================================================
# 2. STUDENT EVALUATION AGENT
# ============================================================

def evaluate_student(state: LearningState):
    """
    Evaluate student performance using the existing
    adaptive decision logic in agent.py.
    """

    decision = decide(
        state["topic"],
        state["quiz_score"],
    )

    return {
        "difficulty": decision["difficulty"],
        "next_action": decision["action"],
        "reason": decision["reason"],
    }


# ============================================================
# 3. ADAPTIVE DECISION ROUTER
# ============================================================

def route_student(state: LearningState):
    """
    Route the student to the appropriate learning agent.

    Supports both 'reteach' and 'relearn' terminology.
    """

    action = state["next_action"].strip().lower()

    if action in ("reteach", "relearn"):
        return "relearn"

    if action == "practice":
        return "practice"

    if action == "advance":
        return "advance"

    raise ValueError(
        f"Unsupported learning action: {action}"
    )


# ============================================================
# 4. RETEACH AGENT
# ============================================================

def relearn_agent(state: LearningState):
    """
    Recommend foundational lessons when the student
    needs additional explanation.
    """

    topic = state["topic"]
    score = state["quiz_score"]

    recommendation = (
        f"Your current score in {topic} is {score:.0f}%. "
        f"You would benefit from reviewing the fundamentals "
        f"of {topic}. "
        "Use the AI Tutor to revisit important concepts, "
        "study examples from the Knowledge Base, "
        "and complete another assessment."
    )

    return {
        "recommendation": recommendation
    }


# ============================================================
# 5. PRACTICE AGENT
# ============================================================

def practice_agent(state: LearningState):
    """
    Recommend additional exercises when the student
    understands some concepts but needs more practice.
    """

    topic = state["topic"]
    score = state["quiz_score"]

    recommendation = (
        f"Your current score in {topic} is {score:.0f}%. "
        f"You are making progress, but additional practice "
        f"will help strengthen your understanding. "
        "Complete more practice questions, "
        "review incorrect answers, "
        "and ask the AI Tutor to explain difficult concepts."
    )

    return {
        "recommendation": recommendation
    }


# ============================================================
# 6. ADVANCED LEARNING AGENT
# ============================================================

def advance_agent(state: LearningState):
    """
    Recommend more challenging learning material when
    the student demonstrates sufficient mastery.
    """

    topic = state["topic"]
    score = state["quiz_score"]

    recommendation = (
        f"Excellent work! You scored {score:.0f}% in {topic}. "
        "You have demonstrated strong understanding "
        "of the current learning material. "
        "You are ready to explore more advanced concepts, "
        "solve challenging problems, "
        "and move toward the next learning objective."
    )

    return {
        "recommendation": recommendation
    }


# ============================================================
# 7. BUILD LANGGRAPH WORKFLOW
# ============================================================

builder = StateGraph(LearningState)

# Add learning agents
builder.add_node(
    "evaluate_student",
    evaluate_student
)

builder.add_node(
    "relearn_agent",
    relearn_agent
)

builder.add_node(
    "practice_agent",
    practice_agent
)

builder.add_node(
    "advance_agent",
    advance_agent
)

# Start with student evaluation
builder.add_edge(
    START,
    "evaluate_student"
)

# Conditional routing based on student performance
builder.add_conditional_edges(
    "evaluate_student",
    route_student,
    {
        "relearn": "relearn_agent",
        "practice": "practice_agent",
        "advance": "advance_agent",
    },
)

# End workflow after recommendation
builder.add_edge(
    "relearn_agent",
    END
)

builder.add_edge(
    "practice_agent",
    END
)

builder.add_edge(
    "advance_agent",
    END
)

# Compile workflow
learning_graph = builder.compile()


# ============================================================
# 8. RUN ADAPTIVE LEARNING AGENT
# ============================================================

def run_learning_agent(
    student_id,
    topic,
    quiz_score,
):
    """
    Execute the complete adaptive learning workflow.

    Parameters:
        student_id: Student identifier
        topic: Learning topic
        quiz_score: Student quiz score (0-100)

    Returns:
        Final LangGraph state containing:
        - Student information
        - Quiz score
        - Difficulty
        - Next learning action
        - Decision explanation
        - Personalized recommendation
    """

    score = float(quiz_score)

    if not 0 <= score <= 100:
        raise ValueError(
            "Quiz score must be between 0 and 100."
        )

    initial_state = {
        "student_id": student_id,
        "topic": topic,
        "quiz_score": score,
        "difficulty": "",
        "next_action": "",
        "reason": "",
        "recommendation": "",
    }

    result = learning_graph.invoke(initial_state)

    return result


# ============================================================
# 9. TEST WORKFLOW
# ============================================================

if __name__ == "__main__":

    print("=" * 55)
    print("LEARNPILOT AI - ADAPTIVE LEARNING WORKFLOW")
    print("=" * 55)

    test_scores = [40, 65, 95]

    for score in test_scores:

        result = run_learning_agent(
            student_id="student_001",
            topic="Python Loops",
            quiz_score=score,
        )

        print("\n" + "-" * 55)

        print("Student:", result["student_id"])

        print("Topic:", result["topic"])

        print("Quiz Score:", result["quiz_score"])

        print("Difficulty:", result["difficulty"])

        print("Next Action:", result["next_action"])

        print("Reason:", result["reason"])

        print(
            "Personalized Recommendation:",
            result["recommendation"],
        )

        print("-" * 55)

    print("\nAll example workflows completed successfully.")
