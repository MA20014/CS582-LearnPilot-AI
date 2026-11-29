
"""
LearnPilot AI - Stage 9C.7
Persistent Multi-Agent Workflow History
"""

import json
from datetime import datetime, timezone

from student_memory import (
    memory_connection,
    validate_student,
    validate_topic,
)


# ============================================================
# 1. INITIALIZE WORKFLOW HISTORY
# ============================================================

def initialize_workflow_history(db_path=None):

    with memory_connection(db_path) as conn:

        conn.executescript("""
            CREATE TABLE IF NOT EXISTS lp2_workflow_history (
                workflow_id TEXT PRIMARY KEY,
                student_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                score REAL,
                difficulty TEXT,
                action TEXT,
                selected_agent TEXT,
                status TEXT NOT NULL,
                summary TEXT,
                resource_type TEXT,
                trace_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS
                idx_lp2_workflow_student
            ON lp2_workflow_history (
                student_id,
                topic,
                created_at
            );
        """)


# ============================================================
# 2. SAVE WORKFLOW EXECUTION
# ============================================================

def save_workflow_execution(result, db_path=None):

    student_id = validate_student(result["student_id"])
    topic = validate_topic(result["topic"])

    workflow_id = result["workflow_id"]

    if not workflow_id:
        raise ValueError("Workflow ID is required.")

    trace = result.get("trace", [])

    if not isinstance(trace, list):
        raise ValueError("Execution trace must be a list.")

    resource = result.get("resource", {})

    # Save only execution metadata.
    # Do not save API keys, prompts or complete AI responses.

    safe_trace = [
        {
            "step": event["step"],
            "agent": event["agent"],
            "status": event["status"],
            "message": event["message"],
            "timestamp": event["timestamp"],
        }
        for event in trace
    ]

    initialize_workflow_history(db_path)

    with memory_connection(db_path) as conn:

        conn.execute("""
            INSERT INTO lp2_workflow_history (
                workflow_id,
                student_id,
                topic,
                score,
                difficulty,
                action,
                selected_agent,
                status,
                summary,
                resource_type,
                trace_json,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(workflow_id) DO NOTHING
        """, (
            workflow_id,
            student_id,
            topic,
            result.get("score"),
            result.get("difficulty"),
            result.get("action"),
            result.get("selected_agent"),
            result.get("status", "unknown"),
            result.get("summary", ""),
            resource.get("type"),
            json.dumps(safe_trace, ensure_ascii=False),
            datetime.now(timezone.utc).isoformat(),
        ))

    return workflow_id


# ============================================================
# 3. RETRIEVE STUDENT WORKFLOW HISTORY
# ============================================================

def get_workflow_history(
    student_id,
    topic=None,
    limit=20,
    db_path=None,
):

    student_id = validate_student(student_id)

    if type(limit) is not int or limit < 1:
        raise ValueError("Limit must be a positive integer.")

    initialize_workflow_history(db_path)

    query = """
        SELECT *
        FROM lp2_workflow_history
        WHERE student_id = ?
    """

    parameters = [student_id]

    if topic is not None:

        validate_topic(topic)

        query += " AND topic = ?"
        parameters.append(topic)

    query += """
        ORDER BY created_at DESC, workflow_id DESC
        LIMIT ?
    """

    parameters.append(limit)

    with memory_connection(db_path) as conn:

        rows = conn.execute(
            query,
            parameters,
        ).fetchall()

    results = []

    for row in rows:

        item = dict(row)

        item["trace"] = json.loads(
            item.pop("trace_json")
        )

        results.append(item)

    return results


# ============================================================
# 4. RETRIEVE INDIVIDUAL WORKFLOW
# ============================================================

def get_workflow_details(
    student_id,
    workflow_id,
    db_path=None,
):

    student_id = validate_student(student_id)

    initialize_workflow_history(db_path)

    with memory_connection(db_path) as conn:

        row = conn.execute("""
            SELECT *
            FROM lp2_workflow_history
            WHERE student_id = ?
              AND workflow_id = ?
        """, (
            student_id,
            workflow_id,
        )).fetchone()

    if row is None:
        return None

    result = dict(row)

    result["trace"] = json.loads(
        result.pop("trace_json")
    )

    return result


# ============================================================
# 5. RETRIEVE WORKFLOW STATISTICS
# ============================================================

def get_workflow_statistics(
    student_id,
    db_path=None,
):

    student_id = validate_student(student_id)

    initialize_workflow_history(db_path)

    with memory_connection(db_path) as conn:

        rows = conn.execute("""
            SELECT status, COUNT(*) AS total
            FROM lp2_workflow_history
            WHERE student_id = ?
            GROUP BY status
        """, (student_id,)).fetchall()

    counts = {
        row["status"]: row["total"]
        for row in rows
    }

    return {
        "total_workflows": sum(counts.values()),
        "completed": counts.get("completed", 0),
        "partial": counts.get("partial", 0),
        "failed": counts.get("failed", 0),
    }


# ============================================================
# 6. INITIALIZATION TEST
# ============================================================

if __name__ == "__main__":

    initialize_workflow_history()

    print("=" * 65)
    print("LEARNPILOT AI - WORKFLOW HISTORY")
    print("=" * 65)

    print("Workflow history table: Ready")
    print("Student-specific retrieval: Ready")
    print("Execution trace storage: Ready")
    print("Duplicate workflow prevention: Ready")

    print("=" * 65)
    print("WORKFLOW HISTORY INITIALIZED")
    print("=" * 65)
