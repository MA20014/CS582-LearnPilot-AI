"""
LearnPilot AI - Stage 9C.6
Adaptive Quiz Agent Integration Test

Validates:
- Persistent student memory
- Intermediate difficulty selection
- Autonomous practice agent routing
- Concept-based question prioritization
- Quiz structure
- Quiz grading
- Agent execution trace
- Workflow completion
"""

from pathlib import Path
from tempfile import TemporaryDirectory
from pprint import pprint

from student_memory import record_attempt
from multi_agent_graph import run_multi_agent_workflow
from adaptive_quiz import (
    evaluate_quiz,
    get_question_count,
)


# ============================================================
# 1. TEST CONFIGURATION
# ============================================================

STUDENT_ID = "Stage9C_Adaptive_Quiz"
TOPIC = "Loops"
MODEL = "gpt-4.1-mini"
QUESTION_COUNT = 3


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
                "range(5) produces five integers."
            ),
            "concept": "Range function",
            "is_correct": False,
        },
        {
            "question": "Which statement terminates a loop?",
            "student_answer": "continue",
            "correct_answer": "break",
            "explanation": (
                "break terminates the nearest enclosing loop."
            ),
            "concept": "Break statement",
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
            "question": "Which loop repeats while a condition is true?",
            "student_answer": "while",
            "correct_answer": "while",
            "explanation": (
                "while evaluates a condition before each iteration."
            ),
            "concept": "While loops",
            "is_correct": True,
        },
        {
            "question": "Which statement skips an iteration?",
            "student_answer": "continue",
            "correct_answer": "continue",
            "explanation": (
                "continue skips the remainder of an iteration."
            ),
            "concept": "Continue statement",
            "is_correct": True,
        },
    ]

    return record_attempt(
        student_id=STUDENT_ID,
        topic=TOPIC,
        score=60.0,
        answers=answers,
        kind="assessment",
        db_path=db_path,
    )


# ============================================================
# 3. DISPLAY WORKFLOW RESULTS
# ============================================================

def display_workflow(result):

    print("\n" + "=" * 70)
    print("MULTI-AGENT ADAPTIVE QUIZ RESULTS")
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
    print("IDENTIFIED STUDENT WEAKNESSES")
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
    quiz = resource["quiz"]

    print("\n" + "=" * 70)
    print("GENERATED ADAPTIVE PRACTICE QUIZ")
    print("=" * 70)

    print("Resource type:", resource["type"])
    print("Title:", resource["title"])
    print("Quiz difficulty:", quiz["difficulty"])
    print("Question count:", quiz["question_count"])

    for index, item in enumerate(
        quiz["questions"], start=1
    ):

        print(f"\nQUESTION {index}")
        print("Concept:", item["concept"])
        print("Difficulty:", item["difficulty"])
        print(item["question"])

        for letter, option in zip(
            "ABCD", item["options"]
        ):
            print(f"  {letter}. {option}")

        print("Correct answer:", item["correct_answer"])
        print("Explanation:", item["explanation"])

    print("\n" + "=" * 70)
    print("WORKFLOW SUMMARY")
    print("=" * 70)

    print(result["summary"])


# ============================================================
# 4. RUN ADAPTIVE QUIZ INTEGRATION TEST
# ============================================================

def run_test():

    print("=" * 70)
    print("LEARNPILOT AI - STAGE 9C.6")
    print("ADAPTIVE QUIZ AGENT INTEGRATION TEST")
    print("=" * 70)

    print("\nQuestion bank size:", get_question_count())

    with TemporaryDirectory() as temp:

        db_path = Path(temp) / "stage9c_quiz_test.db"

        print("\nCreating isolated student assessment...")

        create_student_assessment(db_path)

        print("Assessment created successfully.")
        print("Controlled assessment score: 60%")

        print("\nStarting multi-agent workflow...")

        result = run_multi_agent_workflow(
            student_id=STUDENT_ID,
            topic=TOPIC,
            api_key=None,
            model=MODEL,
            question_count=QUESTION_COUNT,
            db_path=db_path,
        )

        display_workflow(result)

        resource = result["resource"]
        quiz = resource["quiz"]
        questions = quiz["questions"]

        print("\n" + "=" * 70)
        print("AUTOMATED VALIDATION")
        print("=" * 70)

        # CHECK 1
        assert result["score"] == 60.0

        print("PASS 1: Student score retrieved correctly.")

        # CHECK 2
        assert result["difficulty"] == "intermediate"

        print("PASS 2: Intermediate difficulty selected.")

        # CHECK 3
        assert result["action"] == "practice"

        print("PASS 3: Practice action selected.")

        # CHECK 4
        assert result["selected_agent"] == "practice_agent"

        print("PASS 4: Adaptive Quiz Agent selected.")

        # CHECK 5
        weak_concepts = {
            item["concept"]
            for item in result["profile"]["weak_concepts"]
        }

        assert "Range function" in weak_concepts
        assert "Break statement" in weak_concepts

        print("PASS 5: Historical weaknesses retrieved.")

        # CHECK 6
        assert resource["type"] == "practice"
        assert quiz["difficulty"] == "intermediate"
        assert quiz["question_count"] == QUESTION_COUNT
        assert len(questions) == QUESTION_COUNT

        print("PASS 6: Personalized practice quiz created.")

        # CHECK 7
        selected_concepts = {
            item["concept"]
            for item in questions
        }

        assert "Range function" in selected_concepts
        assert "Break statement" in selected_concepts

        assert all(
            item["concept"] in weak_concepts
            for item in questions
        )

        print("PASS 7: Weak concepts prioritized.")

        # CHECK 8
        required_fields = {
            "question",
            "options",
            "correct_answer",
            "explanation",
            "concept",
            "difficulty",
            "topic",
        }

        for item in questions:

            assert required_fields.issubset(item.keys())
            assert len(item["options"]) == 4
            assert len(set(item["options"])) == 4

            assert item["correct_answer"] in item["options"]

            assert item["difficulty"] == "intermediate"
            assert item["topic"] == TOPIC

        correct_answers = [
            item["correct_answer"]
            for item in questions
        ]

        grading = evaluate_quiz(
            quiz,
            correct_answers,
        )

        assert grading["score"] == 100.0
        assert grading["correct_count"] == QUESTION_COUNT

        wrong_answers = [
            next(
                option
                for option in item["options"]
                if option != item["correct_answer"]
            )
            for item in questions
        ]

        wrong_grading = evaluate_quiz(
            quiz,
            wrong_answers,
        )

        assert wrong_grading["score"] == 0.0
        assert len(wrong_grading["mistakes"]) == QUESTION_COUNT

        print("PASS 8: Quiz structure and grading validated.")

        # CHECK 9
        expected_agents = [
            "Student Memory Agent",
            "Evaluation Agent",
            "Planning Agent",
            "Adaptive Quiz Agent",
            "Workflow Summary Agent",
        ]

        actual_agents = [
            event["agent"]
            for event in result["trace"]
        ]

        assert actual_agents == expected_agents

        assert all(
            event["status"] == "completed"
            for event in result["trace"]
        )

        print("PASS 9: Agent execution trace validated.")

        # CHECK 10
        assert result["status"] == "completed"
        assert result["summary"].strip()

        print("PASS 10: Workflow completed successfully.")

        print("\n" + "=" * 70)
        print("ALL 10 ADAPTIVE QUIZ INTEGRATION CHECKS PASSED")
        print("=" * 70)


if __name__ == "__main__":

    run_test()