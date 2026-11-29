
"""
LearnPilot AI - Stage 9C
Initial multi-agent workflow tests.
"""

from pathlib import Path
from tempfile import TemporaryDirectory

from student_memory import record_attempt

from multi_agent_graph import run_multi_agent_workflow


def display_result(result):

    print("\n" + "=" * 65)

    print("Student:", result["student_id"])
    print("Topic:", result["topic"])
    print("Score:", result["score"])
    print("Difficulty:", result["difficulty"])
    print("Action:", result["action"])
    print("Selected Agent:", result["selected_agent"])
    print("Status:", result["status"])
    print("Resource:", result["resource"]["title"])

    print("\nAGENT EXECUTION TRACE")

    for event in result["trace"]:

        print(
            f"{event['step']}. "
            f"{event['agent']} "
            f"[{event['status']}]"
        )

        print("   ", event["message"])

    print("\nSUMMARY")
    print(result["summary"])


def run_tests():

    with TemporaryDirectory() as temp:

        db_path = Path(temp) / "stage9c_test.db"

        # TEST 1: New student

        result = run_multi_agent_workflow(
            student_id="Stage9C_New",
            topic="Loops",
            db_path=db_path,
        )

        display_result(result)

        assert result["action"] == "assess"
        assert result["difficulty"] == "beginner"
        assert result["resource"]["type"] == "diagnostic"
        assert result["status"] == "completed"
        assert len(result["trace"]) == 5

        print("\nTEST 1 PASSED")

        # Create controlled assessment records.

        cases = [
            ("Stage9C_Beginner", 40, "reteach", "beginner"),
            ("Stage9C_Intermediate", 60, "practice", "intermediate"),
            ("Stage9C_Advanced", 100, "advance", "advanced"),
        ]

        for index, case in enumerate(cases, start=2):

            student, score, action, difficulty = case

            answers = []

            for number in range(5):

                correct = number < int(score / 20)

                answers.append({
                    "question": f"Test question {number + 1}",
                    "student_answer": (
                        "Correct" if correct else "Incorrect"
                    ),
                    "correct_answer": "Correct",
                    "explanation": "Controlled test record.",
                    "concept": "Range function",
                    "is_correct": correct,
                })

            record_attempt(
                student_id=student,
                topic="Loops",
                score=score,
                answers=answers,
                kind="assessment",
                db_path=db_path,
            )

            result = run_multi_agent_workflow(
                student_id=student,
                topic="Loops",
                db_path=db_path,
            )

            display_result(result)

            assert result["action"] == action
            assert result["difficulty"] == difficulty
            assert len(result["trace"]) == 5

            if action == "reteach":

                assert result["resource"]["type"] == "fallback"
                assert result["status"] == "partial"

            elif action == "practice":

                assert result["resource"]["type"] == "practice"
                assert result["status"] == "completed"

            elif action == "advance":

                assert result["resource"]["type"] == "challenge"
                assert result["status"] == "completed"

            print(f"\nTEST {index} PASSED")

        print("\n" + "=" * 65)
        print("ALL 4 INITIAL MULTI-AGENT TESTS PASSED")
        print("=" * 65)


if __name__ == "__main__":

    run_tests()
