
"""
LearnPilot AI - Stage 9C
Central Multi-Agent Learning Orchestrator

Coordinates:
- Student Memory Agent
- Evaluation Agent
- Planning Agent
- Assessment Agent
- Conversational Tutor and RAG Agent
- Adaptive Quiz Agent
- Workflow Summary Agent
"""

from typing import TypedDict, Any
from datetime import datetime, timezone
from uuid import uuid4

from langgraph.graph import StateGraph, START, END

from curriculum import (
    get_topics,
    get_next_topic,
    get_learning_objectives,
)

from student_memory import validate_student

from conversational_tutor import (
    build_tutor_profile,
    ask_conversational_tutor,
)

from graph import run_learning_agent

from adaptive_quiz import generate_adaptive_quiz
from workflow_history import save_workflow_execution


# ============================================================
# 1. WORKFLOW STATE
# ============================================================

class MultiAgentState(TypedDict, total=False):

    workflow_id: str
    student_id: str
    topic: str
    model: str
    db_path: Any
    question_count: int

    profile: dict
    score: Any
    difficulty: str
    action: str
    reason: str

    selected_agent: str
    learning_plan: dict
    resource: dict

    trace: list
    status: str
    summary: str


# ============================================================
# 2. EXECUTION TRACKING
# ============================================================

def trace_event(state, agent, message, status="completed"):

    return [
        *state.get("trace", []),
        {
            "step": len(state.get("trace", [])) + 1,
            "agent": agent,
            "status": status,
            "message": message,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
        }
    ]


# ============================================================
# 3. STUDENT MEMORY AGENT
# ============================================================

def memory_agent(state: MultiAgentState):

    profile = build_tutor_profile(
        student_id=state["student_id"],
        topic=state["topic"],
        db_path=state.get("db_path"),
    )

    weak_concepts = profile.get(
        "weak_concepts", []
    )

    mistakes = profile.get(
        "mistakes", []
    )

    return {
        "profile": profile,
        "score": profile.get("score"),
        "trace": trace_event(
            state,
            "Student Memory Agent",
            (
                f"Retrieved student profile with "
                f"{len(weak_concepts)} weak concepts "
                f"and {len(mistakes)} previous mistakes."
            ),
        ),
    }


# ============================================================
# 4. EVALUATION AGENT
# ============================================================

def evaluation_agent(state: MultiAgentState):

    score = state.get("score")

    if score is None:

        difficulty = "beginner"
        action = "assess"

        reason = (
            "The student has not completed "
            "an assessment for this topic."
        )

    else:

        decision = run_learning_agent(
            student_id=state["student_id"],
            topic=state["topic"],
            quiz_score=score,
        )

        difficulty = decision["difficulty"]
        action = decision["next_action"]
        reason = decision["reason"]

    return {
        "difficulty": difficulty,
        "action": action,
        "reason": reason,
        "trace": trace_event(
            state,
            "Evaluation Agent",
            (
                f"Selected {difficulty} difficulty "
                f"and '{action}' action."
            ),
        ),
    }


# ============================================================
# 5. PLANNING AGENT
# ============================================================

def planning_agent(state: MultiAgentState):

    topic = state["topic"]
    difficulty = state["difficulty"]
    action = state["action"]

    routes = {
        "assess": "assessment_agent",
        "reteach": "tutoring_agent",
        "practice": "practice_agent",
        "advance": "challenge_agent",
    }

    selected_agent = routes[action]

    objectives = get_learning_objectives(
        topic,
        difficulty,
    )

    weak_concepts = state["profile"].get(
        "weak_concepts", []
    )

    plan = {
        "topic": topic,
        "difficulty": difficulty,
        "action": action,
        "objectives": objectives,
        "weak_concepts": weak_concepts,
        "next_curriculum_topic": get_next_topic(topic),
        "selected_agent": selected_agent,
    }

    return {
        "selected_agent": selected_agent,
        "learning_plan": plan,
        "trace": trace_event(
            state,
            "Planning Agent",
            f"Created learning plan and selected {selected_agent}.",
        ),
    }


# ============================================================
# 6. CONDITIONAL ROUTER
# ============================================================

def route_learning_activity(state: MultiAgentState):

    return state["selected_agent"]


# ============================================================
# 7. ASSESSMENT AGENT
# ============================================================

def assessment_agent(state: MultiAgentState):

    quiz = generate_adaptive_quiz(
        student_id=state["student_id"],
        topic=state["topic"],
        num_questions=state["question_count"],
        difficulty="beginner",
        db_path=state.get("db_path"),
    )

    return {
        "resource": {
            "type": "diagnostic",
            "title": "Beginner Diagnostic Assessment",
            "quiz": quiz,
        },
        "trace": trace_event(
            state,
            "Assessment Agent",
            (
                f"Generated {quiz['question_count']} "
                "diagnostic questions."
            ),
        ),
    }


# ============================================================
# 8. PRACTICE AGENT
# ============================================================

def practice_agent(state: MultiAgentState):

    quiz = generate_adaptive_quiz(
        student_id=state["student_id"],
        topic=state["topic"],
        num_questions=state["question_count"],
        difficulty="intermediate",
        db_path=state.get("db_path"),
    )

    return {
        "resource": {
            "type": "practice",
            "title": "Targeted Intermediate Practice",
            "quiz": quiz,
        },
        "trace": trace_event(
            state,
            "Adaptive Quiz Agent",
            (
                f"Generated {quiz['question_count']} "
                "intermediate practice questions "
                "using historical weak concepts."
            ),
        ),
    }


# ============================================================
# 9. ADVANCED CHALLENGE AGENT
# ============================================================

def challenge_agent(state: MultiAgentState):

    quiz = generate_adaptive_quiz(
        student_id=state["student_id"],
        topic=state["topic"],
        num_questions=state["question_count"],
        difficulty="advanced",
        db_path=state.get("db_path"),
    )

    return {
        "resource": {
            "type": "challenge",
            "title": "Advanced Learning Challenge",
            "quiz": quiz,
        },
        "trace": trace_event(
            state,
            "Advanced Challenge Agent",
            (
                f"Generated {quiz['question_count']} "
                "advanced challenge questions."
            ),
        ),
    }


# ============================================================
# 10. WORKFLOW SUMMARY AGENT
# ============================================================

def summary_agent(state: MultiAgentState):

    resource = state.get("resource", {})

    status = (
        "partial"
        if resource.get("type") == "fallback"
        else "completed"
    )

    summary = (
        f"The workflow evaluated "
        f"{state['student_id']} in {state['topic']}, "
        f"selected {state['difficulty']} difficulty "
        f"and recommended '{state['action']}'. "
        f"Learning activity: "
        f"{resource.get('title', 'Unavailable')}."
    )

    return {
        "summary": summary,
        "status": status,
        "trace": trace_event(
            state,
            "Workflow Summary Agent",
            f"Workflow finished with status: {status}.",
        ),
    }


# ============================================================
# 11. BUILD CENTRAL LANGGRAPH WORKFLOW
# ============================================================

def build_multi_agent_graph(api_key=None):

    # Keep the API key outside the returned workflow state.

    def tutoring_agent(state: MultiAgentState):

        if not api_key:

            return {
                "resource": {
                    "type": "fallback",
                    "title": "Tutoring requires API configuration",
                    "message": (
                        "Configure the OpenAI API key "
                        "to generate personalized tutoring."
                    ),
                },
                "trace": trace_event(
                    state,
                    "Conversational Tutor Agent",
                    "API key unavailable.",
                    status="skipped",
                ),
            }

        prompt = (
            f"Help me relearn Python {state['topic']}. "
            "Focus on my previous mistakes and weak concepts. "
            "Use simple explanations and worked examples. "
            "Finish with two short practice exercises."
        )

        result = ask_conversational_tutor(
            student_id=state["student_id"],
            topic=state["topic"],
            question=prompt,
            api_key=api_key,
            model=state["model"],
            mode="review",
            db_path=state.get("db_path"),
        )

        return {
            "resource": {
                "type": "lesson",
                "title": "Personalized Reteaching Lesson",
                "answer": result["answer"],
                "sources": result.get("sources", []),
                "grounding": result.get("grounding"),
            },
            "trace": trace_event(
                state,
                "Conversational Tutor Agent",
                (
                    "Completed personalized tutoring "
                    "through the existing RAG workflow. "
                    f"Sources: {len(result.get('sources', []))}."
                ),
            ),
        }

    builder = StateGraph(MultiAgentState)

    builder.add_node("memory_agent", memory_agent)
    builder.add_node("evaluation_agent", evaluation_agent)
    builder.add_node("planning_agent", planning_agent)

    builder.add_node("assessment_agent", assessment_agent)
    builder.add_node("tutoring_agent", tutoring_agent)
    builder.add_node("practice_agent", practice_agent)
    builder.add_node("challenge_agent", challenge_agent)

    builder.add_node("summary_agent", summary_agent)

    builder.add_edge(START, "memory_agent")

    builder.add_edge(
        "memory_agent",
        "evaluation_agent",
    )

    builder.add_edge(
        "evaluation_agent",
        "planning_agent",
    )

    builder.add_conditional_edges(
        "planning_agent",
        route_learning_activity,
        {
            "assessment_agent": "assessment_agent",
            "tutoring_agent": "tutoring_agent",
            "practice_agent": "practice_agent",
            "challenge_agent": "challenge_agent",
        },
    )

    for node in (
        "assessment_agent",
        "tutoring_agent",
        "practice_agent",
        "challenge_agent",
    ):

        builder.add_edge(
            node,
            "summary_agent",
        )

    builder.add_edge(
        "summary_agent",
        END,
    )

    return builder.compile()


# ============================================================
# 12. MAIN WORKFLOW ENTRY POINT
# ============================================================

def run_multi_agent_workflow(
    student_id,
    topic,
    api_key=None,
    model="gpt-4.1-mini",
    question_count=3,
    db_path=None,
):

    student_id = validate_student(student_id)

    if topic not in get_topics():

        raise ValueError(
            f"Invalid curriculum topic: {topic}"
        )

    if (
        type(question_count) is not int
        or not 1 <= question_count <= 5
    ):

        raise ValueError(
            "Question count must be between 1 and 5."
        )

    workflow = build_multi_agent_graph(
        api_key=api_key,
    )

    initial_state = {
        "workflow_id": str(uuid4()),
        "student_id": student_id,
        "topic": topic,
        "model": model,
        "question_count": question_count,
        "db_path": db_path,
        "profile": {},
        "trace": [],
        "status": "running",
    }

    result = workflow.invoke(initial_state)

    save_workflow_execution(
        result,
        db_path=db_path,
    )

    return result
