
"""
LearnPilot AI - Stage 9C.8
Streamlit Multi-Agent Learning Interface
"""

import streamlit as st

from curriculum import get_topics
from multi_agent_graph import run_multi_agent_workflow
from workflow_history import (
    get_workflow_history,
    get_workflow_statistics,
    get_workflow_details,
)


# ============================================================
# 1. AGENT EXECUTION TIMELINE
# ============================================================

def render_execution_trace(trace):

    st.subheader("Agent Execution Timeline")

    if not trace:
        st.info("No execution events are available.")
        return

    for event in trace:

        status = event.get("status", "unknown")

        icons = {
            "completed": "✅",
            "skipped": "⚠️",
            "failed": "❌",
        }

        icon = icons.get(status, "🔵")

        with st.expander(
            f"{icon} Step {event['step']} - "
            f"{event['agent']}",
            expanded=True,
        ):

            st.write(
                f"**Status:** {status.title()}"
            )

            st.write(event.get("message", ""))

            st.caption(
                event.get("timestamp", "")
            )


# ============================================================
# 2. PERSONALIZED LEARNING PLAN
# ============================================================

def render_workflow_plan(result):

    plan = result.get("learning_plan", {})

    st.subheader("Personalized Learning Plan")

    col1, col2, col3 = st.columns(3)

    score = result.get("score")

    col1.metric(
        "Latest Score",
        "Not assessed" if score is None
        else f"{score:.1f}%",
    )

    col2.metric(
        "Difficulty",
        result.get("difficulty", "beginner").title(),
    )

    col3.metric(
        "Recommended Action",
        result.get("action", "assess").title(),
    )

    st.info(result.get("reason", ""))

    st.write(
        "**Selected Agent:**",
        result.get("selected_agent", ""),
    )

    st.markdown("#### Learning Objectives")

    objectives = plan.get("objectives", [])

    if isinstance(objectives, str):
        objectives = [objectives]

    for objective in objectives:
        st.write(f"- {objective}")

    weak_concepts = plan.get("weak_concepts", [])

    with st.expander("Identified Weak Concepts"):

        if weak_concepts:

            for item in weak_concepts:

                concept = (
                    item.get("concept", str(item))
                    if isinstance(item, dict)
                    else str(item)
                )

                st.write(f"- {concept}")

        else:
            st.info(
                "No historical weak concepts identified."
            )

    next_topic = plan.get("next_curriculum_topic")

    if next_topic:
        st.caption(
            f"Next curriculum topic: {next_topic}"
        )


# ============================================================
# 3. INTERACTIVE WORKFLOW QUIZ
# ============================================================

def render_workflow_quiz(
    result,
    session,
    submit_callback,
):

    resource = result["resource"]
    quiz = resource["quiz"]
    workflow_id = result["workflow_id"]

    st.subheader(resource["title"])

    st.caption(
        f"Difficulty: {quiz['difficulty'].title()} | "
        f"Questions: {quiz['question_count']}"
    )

    if session.get("quiz_result") is None:

        with st.form(
            f"orchestrator_quiz_{workflow_id}"
        ):

            answers = []

            for index, question in enumerate(
                quiz["questions"]
            ):

                st.markdown(
                    f"**Question {index + 1}**"
                )

                st.text(question["question"])

                answer = st.radio(
                    "Choose your answer",
                    question["options"],
                    index=None,
                    key=(
                        f"orchestrator_answer_"
                        f"{workflow_id}_{index}"
                    ),
                )

                answers.append(answer)

                st.divider()

            submitted = st.form_submit_button(
                "Submit Learning Activity"
            )

        if submitted:

            if any(
                answer is None
                for answer in answers
            ):

                st.warning(
                    "Please answer every question."
                )

                return

            kind = (
                "diagnostic"
                if resource["type"] == "diagnostic"
                else "practice"
            )

            try:

                submission = submit_callback(
                    student=result["student_id"],
                    topic=result["topic"],
                    quiz=quiz,
                    answers=answers,
                    kind=kind,
                )

                session["quiz_result"] = submission

                st.rerun()

            except Exception:

                st.error(
                    "Quiz submission could not be "
                    "completed. Check the application "
                    "and database configuration."
                )

                return

    submission = session.get("quiz_result")

    if submission is not None:

        graded = submission["result"]

        st.success(
            "Learning activity completed."
        )

        for warning in submission.get("warnings", []):
            st.warning(warning)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Score",
            f"{graded['score']:.1f}%",
        )

        col2.metric(
            "Correct",
            graded["correct_count"],
        )

        col3.metric(
            "Incorrect",
            graded["incorrect_count"],
        )

        st.progress(
            min(max(graded["score"] / 100, 0), 1)
        )

        st.subheader("Updated Learning Recommendation")

        st.write(
            "**Next Action:**",
            graded["recommended_action"].title(),
        )

        st.write(
            "**Next Difficulty:**",
            graded["next_difficulty"].title(),
        )

        st.info(graded["reason"])

        st.success(graded["recommendation"])

        st.subheader("Answer Review")

        for index, item in enumerate(
            graded["answers"]
        ):

            icon = (
                "✅" if item["is_correct"]
                else "❌"
            )

            with st.expander(
                f"{icon} Question {index + 1}"
            ):

                st.write(item["question"])

                st.write(
                    "Your answer:",
                    item["student_answer"],
                )

                st.write(
                    "Correct answer:",
                    item["correct_answer"],
                )

                st.write(
                    "Concept:",
                    item.get("concept", ""),
                )

                st.info(
                    item.get("explanation", "")
                )

        st.caption(
            "Run a new workflow to obtain an "
            "updated learning activity based on "
            "your latest score."
        )


# ============================================================
# 4. RAG TUTORING RESOURCE
# ============================================================

def render_tutoring_resource(resource):

    st.subheader(
        resource.get(
            "title",
            "Personalized Tutoring",
        )
    )

    st.markdown(
        resource.get("answer", "")
    )

    grounding = resource.get("grounding")

    if grounding:

        with st.expander("Grounding Information"):
            st.write(grounding)

    sources = resource.get("sources", [])

    st.subheader("Retrieved Educational Sources")

    if not sources:

        st.warning(
            "No retrieved sources were returned."
        )

        return

    for index, source in enumerate(sources):

        if isinstance(source, dict):

            metadata = source.get("metadata") or {}

            name = (
                source.get("source")
                or source.get("filename")
                or metadata.get("source")
                or f"Source {index + 1}"
            )

            content = (
                source.get("text")
                or source.get("content")
                or source.get("page_content")
                or source.get("document")
                or ""
            )

            with st.expander(
                f"Source {index + 1}: {name}"
            ):

                if source.get("topic"):
                    st.caption(
                        f"Topic: {source['topic']}"
                    )

                st.write(content or source)

        else:

            with st.expander(
                f"Source {index + 1}"
            ):
                st.write(source)


# ============================================================
# 5. WORKFLOW RESULT
# ============================================================

def render_workflow_result(
    session,
    submit_callback,
):

    result = session["result"]

    status = result.get("status", "unknown")

    if status == "completed":

        st.success(
            "Multi-agent workflow completed."
        )

    elif status == "partial":

        st.warning(
            "Workflow completed with limited functionality."
        )

    else:

        st.warning(
            f"Workflow status: {status}"
        )

    st.caption(
        f"Workflow ID: {result['workflow_id']}"
    )

    plan_tab, activity_tab, trace_tab = st.tabs([
        "Learning Plan",
        "Learning Activity",
        "Agent Execution",
    ])

    with plan_tab:

        render_workflow_plan(result)

        st.subheader("Workflow Summary")

        st.write(result.get("summary", ""))

    with activity_tab:

        resource = result.get("resource", {})
        resource_type = resource.get("type")

        if resource_type in (
            "diagnostic",
            "practice",
            "challenge",
        ):

            render_workflow_quiz(
                result,
                session,
                submit_callback,
            )

        elif resource_type == "lesson":

            render_tutoring_resource(resource)

        elif resource_type == "fallback":

            st.warning(
                resource.get(
                    "message",
                    "Tutoring is unavailable.",
                )
            )

        else:

            st.info(
                "No learning activity was returned."
            )

    with trace_tab:

        st.metric(
            "Execution Events",
            len(result.get("trace", [])),
        )

        render_execution_trace(
            result.get("trace", [])
        )


# ============================================================
# 6. PERSISTENT WORKFLOW HISTORY
# ============================================================

def render_workflow_history(student, db_path):

    st.subheader("Persistent Workflow History")

    try:

        stats = get_workflow_statistics(
            student_id=student,
            db_path=db_path,
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total",
            stats["total_workflows"],
        )

        col2.metric(
            "Completed",
            stats["completed"],
        )

        col3.metric(
            "Partial",
            stats["partial"],
        )

        col4.metric(
            "Failed",
            stats["failed"],
        )

        history = get_workflow_history(
            student_id=student,
            limit=30,
            db_path=db_path,
        )

        if not history:

            st.info(
                "No multi-agent workflows have "
                "been recorded for this student."
            )

            return

        rows = []

        for item in history:

            rows.append({
                "Topic": item["topic"],
                "Score": item["score"],
                "Difficulty": item["difficulty"],
                "Action": item["action"],
                "Status": item["status"],
                "Created": item["created_at"],
            })

        st.dataframe(
            rows,
            width="stretch",
            hide_index=True,
        )

        labels = {
            item["workflow_id"]: (
                f"{item['topic']} | "
                f"{item['action']} | "
                f"{item['created_at']}"
            )
            for item in history
        }

        selected = st.selectbox(
            "Inspect a previous workflow",
            list(labels),
            format_func=lambda value: labels[value],
            key=f"orchestrator_history_{student}",
        )

        details = get_workflow_details(
            student_id=student,
            workflow_id=selected,
            db_path=db_path,
        )

        if details:

            st.write(
                details.get("summary", "")
            )

            render_execution_trace(
                details.get("trace", [])
            )

        st.caption(
            "History stores workflow metadata and "
            "execution traces, not complete AI lessons."
        )

    except Exception:

        st.error(
            "Workflow history could not be loaded. "
            "Check the database configuration."
        )


# ============================================================
# 7. MAIN STREAMLIT PAGE
# ============================================================

def render_multi_agent_orchestrator(
    student,
    api_key,
    model,
    db_path,
    submit_callback,
):

    st.header("🤖 AI Learning Orchestrator")

    st.caption(
        "Autonomous personalized learning powered "
        "by LangGraph, student memory, OpenAI, "
        "ChromaDB and SQLite."
    )

    st.write(
        f"**Active Student:** {student}"
    )

    workflow_tab, history_tab = st.tabs([
        "Run Learning Workflow",
        "Workflow History",
    ])

    with workflow_tab:

        topic = st.selectbox(
            "Select your learning topic",
            get_topics(),
            key=f"orchestrator_topic_{student}",
        )

        question_count = st.selectbox(
            "Number of quiz questions",
            [1, 2, 3, 4, 5],
            index=2,
            key=f"orchestrator_count_{student}",
        )

        configuration = (
            student,
            topic,
            question_count,
        )

        session_key = (
            f"orchestrator_session_{student}"
        )

        if not api_key:

            st.warning(
                "OpenAI is not configured. "
                "Quiz workflows remain available, "
                "but AI tutoring may be limited."
            )

        if st.button(
            "Run Personalized AI Workflow",
            type="primary",
            key=f"orchestrator_run_{student}",
        ):

            st.session_state.pop(
                session_key,
                None,
            )

            with st.spinner(
                "Coordinating your learning agents..."
            ):

                try:

                    result = run_multi_agent_workflow(
                        student_id=student,
                        topic=topic,
                        api_key=api_key,
                        model=model,
                        question_count=question_count,
                        db_path=db_path,
                    )

                    st.session_state[session_key] = {
                        "configuration": configuration,
                        "result": result,
                        "quiz_result": None,
                    }

                except Exception:

                    st.error(
                        "The multi-agent workflow "
                        "could not be completed. "
                        "Check the API, knowledge base "
                        "and database configuration."
                    )

        session = st.session_state.get(
            session_key
        )

        if session:

            if (
                session["configuration"]
                == configuration
            ):

                render_workflow_result(
                    session,
                    submit_callback,
                )

            else:

                st.info(
                    "Your settings have changed. "
                    "Run a new workflow to continue."
                )

        else:

            st.info(
                "Select a topic and run the workflow. "
                "The agents will automatically choose "
                "the appropriate learning activity."
            )

    with history_tab:

        render_workflow_history(
            student,
            db_path,
        )
