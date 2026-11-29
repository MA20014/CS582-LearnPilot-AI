
"""
LearnPilot AI - Stage 9C.5

Live multi-agent tutoring and RAG integration test.

Tests:
- Persistent student memory
- Concept-level weaknesses
- LangGraph evaluation
- Autonomous agent selection
- Personalized conversational tutoring
- ChromaDB retrieval
- OpenAI lesson generation
- Workflow execution trace
"""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from pprint import pprint

from dotenv import load_dotenv

from student_memory import record_attempt
from multi_agent_graph import run_multi_agent_workflow


# ============================================================
# 1. API CONFIGURATION
# ============================================================

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

# Fall back to existing Streamlit secrets
if not API_KEY:
    try:
        import streamlit as st

        API_KEY = st.secrets.get("OPENAI_API_KEY")

    except Exception:
        API_KEY = None

MODEL = "gpt-4.1-mini"


# ============================================================
# 2. CREATE CONTROLLED STUDENT ASSESSMENT
# ============================================================

def create_student_assessment(db_path):

    answers = [
        {
            "question": "How many iterations does range(5) produce?",
            "student_answer": "4",
            "correct_answer": "5",
            "explanation": (
                "range(5) produces the integers 0 through 4."
            ),
            "concept": "Range function",
            "is_correct": False,
        },
        {
            "question": "Which keyword exits a loop?",
            "student_answer": "continue",
            "correct_answer": "break",
            "explanation": (
                "break immediately exits the nearest loop."
            ),
            "concept": "Break statement",
            "is_correct": False,
        },
        {
            "question": "Which loop repeats while a condition is true?",
            "student_answer": "for",
            "correct_answer": "while",
            "explanation": (
                "A while loop repeats while its condition is true."
            ),
            "concept": "While loops",
            "is_correct": False,
        },
        {
            "question": "Which keyword creates a for loop?",
            "student_answer": "for",
            "correct_answer": "for",
            "explanation": (
                "Python uses for to iterate over sequences."
            ),
            "concept": "For loops",
            "is_correct": True,
        },
        {
            "question": "Which statement skips an iteration?",
            "student_answer": "continue",
            "correct_answer": "continue",
            "explanation": (
                "continue skips the remaining statements "
                "in the current iteration."
            ),
            "concept": "Continue statement",
            "is_correct": True,
        },
    ]

    result = record_attempt(
        student_id="Stage9C_Live_RAG",
        topic="Loops",
        score=40.0,
        answers=answers,
        kind="assessment",
        db_path=db_path,
    )

    return result


# ============================================================
# 3. DISPLAY WORKFLOW RESULTS
# ============================================================

def display_workflow(result):

    print("\n" + "=" * 70)
    print("MULTI-AGENT LIVE WORKFLOW RESULTS")
    print("=" * 70)

    print("Workflow ID:", result["workflow_id"])
    print("Student:", result["student_id"])
    print("Topic:", result["topic"])
    print("Score:", result["score"])
    print("Difficulty:", result["difficulty"])
    print("Action:", result["action"])
    print("Selected agent:", result["selected_agent"])
    print("Status:", result["status"])

    print("\n" + "=" * 70)
    print("IDENTIFIED WEAK CONCEPTS")
    print("=" * 70)

    pprint(result["profile"]["weak_concepts"])

    print("\n" + "=" * 70)
    print("PERSONALIZED LEARNING PLAN")
    print("=" * 70)

    pprint(result["learning_plan"])

    print("\n" + "=" * 70)
    print("AGENT EXECUTION TRACE")
    print("=" * 70)

    for event in result["trace"]:

        print(
            f"{event['step']}. "
            f"{event['agent']} "
            f"[{event['status']}]"
        )

        print("   ", event["message"])

    resource = result["resource"]

    print("\n" + "=" * 70)
    print("GENERATED LEARNING RESOURCE")
    print("=" * 70)

    print("Type:", resource["type"])
    print("Title:", resource["title"])
    print("Grounding:", resource.get("grounding"))

    print("\nAI-GENERATED PERSONALIZED LESSON\n")

    print(
        resource.get(
            "answer",
            resource.get("message", "No lesson generated."),
        )
    )

    print("\n" + "=" * 70)
    print("RETRIEVED KNOWLEDGE BASE SOURCES")
    print("=" * 70)

    sources = resource.get("sources", [])

    print("Number of sources:", len(sources))

    pprint(sources)

    print("\n" + "=" * 70)
    print("WORKFLOW SUMMARY")
    print("=" * 70)

    print(result["summary"])


# ============================================================
# 4. RUN LIVE INTEGRATION TEST
# ============================================================

def run_live_test():

    print("=" * 70)
    print("LEARNPILOT AI - STAGE 9C.5")
    print("LIVE MULTI-AGENT RAG INTEGRATION TEST")
    print("=" * 70)

    if not API_KEY:

        raise RuntimeError(
            "OPENAI_API_KEY is missing. "
            "Check your existing API configuration."
        )

    print("\nOpenAI API configuration: Available")
    print("Model:", MODEL)

    with TemporaryDirectory() as temp:

        db_path = Path(temp) / "stage9c_live_test.db"

        print("\nCreating isolated student assessment...")

        create_student_assessment(db_path)

        print("Assessment created successfully.")
        print("Controlled assessment score: 40%")

        print("\nStarting live multi-agent workflow...")
        print("Waiting for OpenAI and ChromaDB...")

        result = run_multi_agent_workflow(
            student_id="Stage9C_Live_RAG",
            topic="Loops",
            api_key=API_KEY,
            model=MODEL,
            question_count=3,
            db_path=db_path,
        )

        display_workflow(result)

        print("\n" + "=" * 70)
        print("AUTOMATED VALIDATION")
        print("=" * 70)

        assert result["score"] == 40.0
        print("PASS: Student score retrieved correctly.")

        assert result["difficulty"] == "beginner"
        print("PASS: Beginner difficulty selected.")

        assert result["action"] == "reteach"
        print("PASS: Reteaching action selected.")

        assert result["selected_agent"] == "tutoring_agent"
        print("PASS: Conversational tutor selected.")

        assert len(result["profile"]["weak_concepts"]) >= 3
        print("PASS: Student weaknesses retrieved.")

        assert result["resource"]["type"] == "lesson"
        print("PASS: Personalized lesson generated.")

        assert result["resource"].get("answer", "").strip()
        print("PASS: AI response is not empty.")

        assert result["resource"].get("sources")
        print("PASS: Knowledge base sources retrieved.")

        assert len(result["trace"]) == 5
        print("PASS: Agent execution trace recorded.")

        assert result["status"] == "completed"
        print("PASS: Workflow completed successfully.")

        print("\n" + "=" * 70)
        print("ALL 10 LIVE MULTI-AGENT CHECKS PASSED")
        print("=" * 70)


if __name__ == "__main__":

    run_live_test()
