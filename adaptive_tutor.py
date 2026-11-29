
"""Adaptive tutoring integration for LearnPilot AI.

Connects the existing LangGraph learning agent with
the ChromaDB/RAG tutor.
"""

from graph import run_learning_agent
from rag_graph import run_rag_tutor


ACTION_LEVELS = {
    "reteach": "beginner",
    "practice": "intermediate",
    "advance": "advanced",
}


def get_learning_decision(student, topic, score):
    """Run the existing LangGraph learning workflow."""
    score = float(score)

    if not 0 <= score <= 100:
        raise ValueError("Quiz score must be between 0 and 100.")

    result = run_learning_agent(student, topic, score)

    action = str(result["next_action"]).strip().lower()

    if action not in ACTION_LEVELS:
        raise ValueError(
            f"Unsupported LangGraph action: {action}"
        )

    return {
        "student": student,
        "topic": topic,
        "score": score,
        "action": action,
        "difficulty": result.get(
            "difficulty", ACTION_LEVELS[action]
        ),
        "reason": result.get("reason", ""),
    }


def build_learning_prompt(decision):
    """Create a learning activity based on the agent decision."""
    topic = decision["topic"]
    action = decision["action"]

    if action == "reteach":
        return (
            f"Teach me {topic} from the beginning. "
            "Explain the essential concepts in simple language. "
            "Use a beginner-friendly Python example. "
            "Explain common mistakes and give me two easy "
            "practice questions with answers."
        )

    if action == "practice":
        return (
            f"Help me improve my understanding of {topic}. "
            "Briefly review the important concepts. "
            "Show one intermediate Python example. "
            "Explain common errors and provide three "
            "practice questions with answers."
        )

    return (
        f"I have demonstrated strong understanding of {topic}. "
        "Introduce a more challenging concept supported by "
        "the learning materials. Provide an advanced Python "
        "example and two challenging practice questions "
        "with answers."
    )


def generate_adaptive_lesson(
    student,
    topic,
    score,
    lesson,
    api_key,
    model="gpt-4.1-mini",
    owner="shared",
):
    """Evaluate, retrieve learning materials, and teach."""
    if not api_key:
        raise ValueError("OpenAI API key is missing.")

    decision = get_learning_decision(student, topic, score)
    prompt = build_learning_prompt(decision)

    answer, sources = run_rag_tutor(
        question=prompt,
        topic=topic,
        level=ACTION_LEVELS[decision["action"]],
        lesson=lesson,
        api_key=api_key,
        model=model,
        owner=owner,
        retrieval_query=(
            f"Python {topic} "
            f"{ACTION_LEVELS[decision['action']]} "
            "explanations, examples and exercises"
        ),
    )

    return {
        **decision,
        "prompt": prompt,
        "explanation": answer,
        "sources": sources,
        "grounding": (
            "ChromaDB RAG"
            if sources
            else "Verified built-in lesson"
        ),
    }
