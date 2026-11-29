
"""
LearnPilot AI - Stage 9C.7
Automated Execution Tracking Tests
"""

from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timezone
from uuid import UUID

from student_memory import (
    record_attempt,
    get_attempt_history,
)

from multi_agent_graph import (
    run_multi_agent_workflow,
)

from workflow_history import (
    save_workflow_execution,
    get_workflow_history,
    get_workflow_details,
    get_workflow_statistics,
)


def run_test():

    print("=" * 70)
    print("STAGE 9C.7 - AGENT EXECUTION TRACKING")
    print("=" * 70)

    # Use a temporary database to protect existing student data.

    with TemporaryDirectory() as directory:

        db_path = Path(directory) / "tracking_test.db"

        student = "Stage9C_Tracking_Test"
        other_student = "Stage9C_Tracking_Other"
        topic = "Loops"

        # ----------------------------------------------------
        # TEST 1: CREATE CONTROLLED ASSESSMENT
        # ----------------------------------------------------

        record_attempt(
            student_id=student,
            topic=topic,
            score=60,
            kind="assessment",
            db_path=db_path,
        )

        original_attempts = get_attempt_history(
            student,
            db_path=db_path,
        )

        assert len(original_attempts) == 1

        print("PASS 1: Controlled student assessment created.")

        # ----------------------------------------------------
        # TEST 2: EXECUTE MULTI-AGENT WORKFLOW
        # ----------------------------------------------------

        result = run_multi_agent_workflow(
            student_id=student,
            topic=topic,
            question_count=3,
            db_path=db_path,
        )

        assert result["status"] == "completed"
        assert result["action"] == "practice"

        print("PASS 2: Multi-agent workflow completed.")

        # ----------------------------------------------------
        # TEST 3: VALIDATE UNIQUE WORKFLOW ID
        # ----------------------------------------------------

        workflow_id = result["workflow_id"]

        UUID(workflow_id)

        second_result = run_multi_agent_workflow(
            student_id=student,
            topic=topic,
            question_count=3,
            db_path=db_path,
        )

        assert workflow_id != second_result["workflow_id"]

        print("PASS 3: Unique workflow identifiers validated.")

        # ----------------------------------------------------
        # TEST 4: VALIDATE AGENT EXECUTION ORDER
        # ----------------------------------------------------

        trace = result["trace"]

        expected_agents = [
            "Student Memory Agent",
            "Evaluation Agent",
            "Planning Agent",
            "Adaptive Quiz Agent",
            "Workflow Summary Agent",
        ]

        actual_agents = [
            event["agent"]
            for event in trace
        ]

        assert actual_agents == expected_agents

        assert [
            event["step"] for event in trace
        ] == list(range(1, len(trace) + 1))

        print("PASS 4: Agent execution order validated.")

        # ----------------------------------------------------
        # TEST 5: VALIDATE TIMESTAMPS
        # ----------------------------------------------------

        timestamps = [
            datetime.fromisoformat(event["timestamp"])
            for event in trace
        ]

        assert all(
            timestamp.utcoffset()
            == timezone.utc.utcoffset(timestamp)
            for timestamp in timestamps
        )

        assert timestamps == sorted(timestamps)

        print("PASS 5: UTC timestamps validated.")

        # ----------------------------------------------------
        # TEST 6: VALIDATE AGENT STATUS AND MESSAGES
        # ----------------------------------------------------

        assert all(
            event["status"] == "completed"
            for event in trace
        )

        assert all(
            event["message"].strip()
            for event in trace
        )

        print("PASS 6: Agent statuses and messages validated.")

        # ----------------------------------------------------
        # TEST 7: VALIDATE PERSISTENT STORAGE
        # ----------------------------------------------------

        history = get_workflow_history(
            student,
            db_path=db_path,
        )

        assert len(history) == 2

        saved = get_workflow_details(
            student,
            workflow_id,
            db_path=db_path,
        )

        assert saved is not None
        assert saved["trace"] == trace
        assert saved["score"] == 60
        assert saved["difficulty"] == "intermediate"
        assert saved["action"] == "practice"

        print("PASS 7: Persistent workflow history validated.")

        # ----------------------------------------------------
        # TEST 8: DUPLICATE PREVENTION
        # ----------------------------------------------------

        save_workflow_execution(
            result,
            db_path=db_path,
        )

        history = get_workflow_history(
            student,
            db_path=db_path,
        )

        assert len(history) == 2

        print("PASS 8: Duplicate workflow prevention validated.")

        # ----------------------------------------------------
        # TEST 9: STUDENT PROFILE SEPARATION
        # ----------------------------------------------------

        other_result = run_multi_agent_workflow(
            student_id=other_student,
            topic=topic,
            question_count=3,
            db_path=db_path,
        )

        assert other_result["action"] == "assess"

        other_history = get_workflow_history(
            other_student,
            db_path=db_path,
        )

        assert len(other_history) == 1

        assert get_workflow_details(
            other_student,
            workflow_id,
            db_path=db_path,
        ) is None

        assert len(get_workflow_history(
            student,
            db_path=db_path,
        )) == 2

        print("PASS 9: Student profile separation validated.")

        # ----------------------------------------------------
        # TEST 10: MISSING API KEY FALLBACK
        # ----------------------------------------------------

        fallback_student = "Stage9C_Tracking_Fallback"

        record_attempt(
            student_id=fallback_student,
            topic=topic,
            score=20,
            kind="assessment",
            db_path=db_path,
        )

        fallback_result = run_multi_agent_workflow(
            student_id=fallback_student,
            topic=topic,
            api_key=None,
            question_count=3,
            db_path=db_path,
        )

        assert fallback_result["action"] == "reteach"
        assert fallback_result["status"] == "partial"

        assert fallback_result["resource"]["type"] == "fallback"

        assert any(
            event["agent"] == "Conversational Tutor Agent"
            and event["status"] == "skipped"
            for event in fallback_result["trace"]
        )

        fallback_stats = get_workflow_statistics(
            fallback_student,
            db_path=db_path,
        )

        assert fallback_stats["partial"] == 1

        print("PASS 10: Missing API key fallback recorded.")

        # ----------------------------------------------------
        # TEST 11: WORKFLOW STATISTICS
        # ----------------------------------------------------

        stats = get_workflow_statistics(
            student,
            db_path=db_path,
        )

        assert stats["total_workflows"] == 2
        assert stats["completed"] == 2
        assert stats["partial"] == 0
        assert stats["failed"] == 0

        print("PASS 11: Workflow statistics validated.")

        # ----------------------------------------------------
        # TEST 12: EXISTING ASSESSMENT PRESERVATION
        # ----------------------------------------------------

        current_attempts = get_attempt_history(
            student,
            db_path=db_path,
        )

        assert current_attempts == original_attempts

        print("PASS 12: Existing assessment records preserved.")

        # ----------------------------------------------------
        # DISPLAY EXECUTION HISTORY
        # ----------------------------------------------------

        print("\n" + "=" * 70)
        print("PERSISTED AGENT EXECUTION TRACE")
        print("=" * 70)

        print("Workflow ID:", saved["workflow_id"])
        print("Student:", saved["student_id"])
        print("Topic:", saved["topic"])
        print("Score:", saved["score"])
        print("Difficulty:", saved["difficulty"])
        print("Action:", saved["action"])
        print("Status:", saved["status"])

        for event in saved["trace"]:

            print(
                f"\n{event['step']}. "
                f"{event['agent']} "
                f"[{event['status']}]"
            )

            print("   Message:", event["message"])
            print("   Timestamp:", event["timestamp"])

        print("\nWORKFLOW STATISTICS")

        for key, value in stats.items():
            print(f"{key}: {value}")

        print("\n" + "=" * 70)
        print("ALL 12 EXECUTION TRACKING TESTS PASSED")
        print("=" * 70)


if __name__ == "__main__":

    run_test()
