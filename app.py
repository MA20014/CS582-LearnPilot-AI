
"""
LearnPilot AI — CS582 Artificial Intelligence

Features:
- Streamlit user interface
- Diagnostic assessments
- Automatic quiz grading
- LangGraph adaptive learning
- Personalized AI lessons
- OpenAI tutoring
- ChromaDB RAG retrieval
- Document knowledge base
- Practice quizzes
- Student progress dashboard
- Agent decision history
- SQLite persistence

This version uses separate versioned SQLite tables to
avoid conflicts with earlier database schemas.
Existing database tables are not deleted or modified.
"""

import os
import json
import sqlite3
import inspect
from pathlib import Path
from datetime import datetime, timezone

import streamlit as st

from agent import decide
from graph import run_learning_agent
from content import TOPICS, LESSONS
from visual_ui import render_visual_learning
from personalization_ui import render_personalized_learning
from conversational_ui import render_conversational_tutor
from knowledge_base_ui import render_knowledge_base as render_knowledge_base_manager
from student_memory import record_attempt
from curriculum import get_topics
from uuid import uuid4
from adaptive_quiz import (
    generate_adaptive_quiz,
    submit_adaptive_quiz,
    build_quiz_feedback,
)
from quiz_bank import get_questions
from multi_agent_ui import render_multi_agent_orchestrator
from ui_theme import apply_global_theme, render_brand_header



# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "learnpilot.db"

st.set_page_config(
    page_title="LearnPilot AI | CS582",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_global_theme()


def get_api_key():
    """Read the OpenAI API key from environment or secrets."""

    key = os.getenv("OPENAI_API_KEY", "")

    if key:
        return key

    try:
        return st.secrets.get("OPENAI_API_KEY", "")
    except Exception:
        return ""


def get_model():
    model = os.getenv("OPENAI_MODEL", "")

    if model:
        return model

    try:
        return st.secrets.get(
            "OPENAI_MODEL",
            "gpt-4.1-mini",
        )
    except Exception:
        return "gpt-4.1-mini"


API_KEY = get_api_key()
MODEL = get_model()


def timestamp():
    return datetime.now(timezone.utc).isoformat()


# ============================================================
# 2. DATABASE
# ============================================================

def get_connection():
    conn = sqlite3.connect(
        str(DB_PATH),
        timeout=30,
    )

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")

    return conn


def initialize_database():
    """
    Create versioned tables.

    Older lp_quiz_results and lp_decisions tables
    remain unchanged, preventing legacy schema errors.
    """

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS lp_v2_quiz_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student TEXT NOT NULL,
                topic TEXT NOT NULL,
                score REAL NOT NULL,
                answers TEXT NOT NULL,
                kind TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS lp_v2_decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student TEXT NOT NULL,
                topic TEXT NOT NULL,
                quiz_score REAL NOT NULL,
                difficulty TEXT NOT NULL,
                next_action TEXT NOT NULL,
                reason TEXT NOT NULL,
                recommendation TEXT,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()


initialize_database()


def save_quiz_result(
    student,
    topic,
    score,
    answers,
    kind="diagnostic",
):
    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO lp_v2_quiz_results
            (
                student,
                topic,
                score,
                answers,
                kind,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                student,
                topic,
                float(score),
                json.dumps(answers),
                kind,
                timestamp(),
            ),
        )

        conn.commit()


def save_agent_decision(student, topic, score, result):

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO lp_v2_decisions
            (
                student,
                topic,
                quiz_score,
                difficulty,
                next_action,
                reason,
                recommendation,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                student,
                topic,
                float(score),
                result.get("difficulty", "beginner"),
                result.get("next_action", "reteach"),
                result.get("reason", ""),
                result.get("recommendation", ""),
                timestamp(),
            ),
        )

        conn.commit()


def get_quiz_history(student):

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT *
            FROM lp_v2_quiz_results
            WHERE student = ?
            ORDER BY id DESC
            """,
            (student,),
        ).fetchall()

    return [dict(row) for row in rows]


def get_decision_history(student):

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT *
            FROM lp_v2_decisions
            WHERE student = ?
            ORDER BY id DESC
            """,
            (student,),
        ).fetchall()

    return [dict(row) for row in rows]


def latest_score(student, topic):

    history = get_quiz_history(student)

    for record in history:
        if record["topic"] == topic:
            return float(record["score"])

    return None


def synchronize_student_memory(
    student,
    topic,
    score,
    review,
    kind="diagnostic",
):
    """
    Synchronize main application assessment results
    with LearnPilot AI 2.0 persistent student memory.
    """

    if topic not in get_topics():
        raise ValueError(
            f"Unsupported curriculum topic: {topic}"
        )

    concept_mapping = {
        "Which keyword creates a for loop?": "For loops",
        "What does range(3) generate?": "Range function",
        "Which keyword exits a loop?": "Break statement",
        "Which loop repeats while a condition is true?": "While loops",
        "What does continue do?": "Continue statement",

        "Which operator assigns a value?": "Assignment",
        "Which is a valid variable name?": "Variable names",
        "What is the type of x = 10?": "Data types",
        "What does print(x) do?": "Stored values",
        "Which value is a string?": "Strings",

        "Which keyword defines a function?": "Function definition",
        "Which keyword sends a value back?": "Return values",
        "What is a function parameter?": "Parameters",
        "How do you call a function named hello?": "Function calls",
        "What does a function return by default?": "Return values",
    }

    memory_answers = []

    for item in review:

        question = item["question"]

        memory_answers.append({
            "question": question,
            "student_answer": item["selected"],
            "correct_answer": item["correct"],
            "explanation": item.get("explanation", ""),
            "concept": concept_mapping.get(
                question,
                topic,
            ),
        })

    memory_kind = (
        "assessment"
        if kind == "diagnostic"
        else "practice"
    )

    result = record_attempt(
        student_id=student,
        topic=topic,
        score=float(score),
        answers=memory_answers,
        kind=memory_kind,
        db_path=DB_PATH,
    )

    return result



# ============================================================
# 3. QUIZ QUESTION BANK
# ============================================================

# Questions are supplied by the synchronized quiz bank.

# ============================================================
# 4. LANGGRAPH ADAPTIVE LEARNING
# ============================================================

def evaluate_learning(student, topic, score):

    result = run_learning_agent(
        student,
        topic,
        float(score),
    )

    action = str(
        result.get("next_action", "reteach")
    ).lower()

    difficulty = result.get(
        "difficulty",
        "beginner",
    )

    reason = result.get("reason", "")

    if action == "reteach":
        recommendation = (
            f"Your score in {topic} is {score:.0f}%. "
            "Review the fundamentals, study guided examples, "
            "and complete another assessment."
        )

    elif action == "practice":
        recommendation = (
            f"Your score in {topic} is {score:.0f}%. "
            "You understand some concepts but need more "
            "practice before advancing."
        )

    elif action == "advance":
        recommendation = (
            f"Excellent work! You scored {score:.0f}% "
            f"in {topic}. You are ready for more "
            "challenging learning material."
        )

    else:
        recommendation = (
            f"Continue studying {topic} and "
            "complete another assessment."
        )

    result["next_action"] = action
    result["difficulty"] = difficulty
    result["reason"] = reason
    result["recommendation"] = recommendation

    save_agent_decision(
        student,
        topic,
        score,
        result,
    )

    return result


# ============================================================
# 5. OPENAI CLIENT
# ============================================================

def openai_response(instructions, prompt):

    if not API_KEY:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. "
            "Configure .streamlit/secrets.toml."
        )

    from openai import OpenAI

    client = OpenAI(api_key=API_KEY)

    response = client.responses.create(
        model=MODEL,
        instructions=instructions,
        input=prompt,
    )

    return response.output_text


# ============================================================
# 6. CHROMADB / RAG INTEGRATION
# ============================================================

def retrieve_knowledge(query, top_k=4):
    """
    Call the existing rag.py retrieval function.

    Uses signature inspection so the API key can be
    supplied to versions that require it.
    """

    try:
        from rag import retrieve_documents

        signature = inspect.signature(retrieve_documents)

        kwargs = {}

        if "api_key" in signature.parameters:
            kwargs["api_key"] = API_KEY

        if "top_k" in signature.parameters:
            kwargs["top_k"] = top_k

        elif "n_results" in signature.parameters:
            kwargs["n_results"] = top_k

        elif "k" in signature.parameters:
            kwargs["k"] = top_k

        return retrieve_documents(query, **kwargs)

    except Exception as exc:
        return {
            "error": str(exc),
            "documents": [],
        }


def normalize_sources(result):
    """
    Convert common retrieval result formats into
    text chunks with source metadata.
    """

    if isinstance(result, dict):

        if result.get("error"):
            return [], result["error"]

        items = result.get(
            "documents",
            result.get("sources", []),
        )

    elif isinstance(result, list):
        items = result

    else:
        items = []

    sources = []

    for index, item in enumerate(items):

        if isinstance(item, str):
            sources.append({
                "text": item,
                "source": f"Document {index + 1}",
            })

        elif isinstance(item, dict):

            metadata = item.get("metadata") or {}

            sources.append({
                "text": (
                    item.get("text")
                    or item.get("content")
                    or item.get("page_content")
                    or ""
                ),
                "source": (
                    item.get("source")
                    or metadata.get("source")
                    or f"Document {index + 1}"
                ),
            })

        elif hasattr(item, "page_content"):

            metadata = getattr(item, "metadata", {}) or {}

            sources.append({
                "text": item.page_content,
                "source": metadata.get(
                    "source",
                    f"Document {index + 1}",
                ),
            })

    return sources, None


def build_rag_context(query):

    result = retrieve_knowledge(query)

    sources, error = normalize_sources(result)

    if error:
        return "", [], error

    context_parts = []

    for index, source in enumerate(sources):

        if source["text"]:

            context_parts.append(
                f"[Source {index + 1}]\n"
                f"Document: {source['source']}\n"
                f"{source['text']}"
            )

    return "\n\n".join(context_parts), sources, None


# ============================================================
# 7. AI TUTOR
# ============================================================

def ask_tutor(topic, question, score=None):

    context, sources, retrieval_error = build_rag_context(
        question
    )

    verified_lesson = LESSONS.get(topic, "")

    instructions = """
You are LearnPilot AI, a helpful Python programming tutor.

Rules:
1. Explain concepts clearly and accurately.
2. Adapt explanations to the student's performance.
3. Use retrieved documents when relevant.
4. Cite retrieved evidence using [Source 1], etc.
5. Never invent document facts or citations.
6. If a document-specific answer is unsupported,
   explicitly say that the retrieved material
   does not establish the answer.
7. Do not execute student-submitted code.
8. Include examples when helpful.
9. End with one short practice question.
"""

    if score is not None:
        instructions += (
            f"\nStudent's latest quiz score: {score:.0f}%."
        )

    prompt = f"""
Topic: {topic}

Verified lesson:
{verified_lesson}

Retrieved documents:
{context if context else "No retrieved document evidence."}

Student question:
{question}
"""

    answer = openai_response(
        instructions,
        prompt,
    )

    return answer, sources, retrieval_error


# ============================================================
# 8. PERSONALIZED LESSON GENERATOR
# ============================================================

def generate_personalized_lesson(
    student,
    topic,
    score,
):

    decision = run_learning_agent(
        student,
        topic,
        float(score),
    )

    action = decision.get(
        "next_action",
        "reteach",
    )

    difficulty = decision.get(
        "difficulty",
        "beginner",
    )

    query = (
        f"Explain {topic} in Python with examples, "
        "common mistakes and practice exercises."
    )

    context, sources, retrieval_error = build_rag_context(
        query
    )

    instructions = """
You are an adaptive Python programming tutor.

Create a personalized educational lesson.

Include:
1. Lesson title
2. Learning objectives
3. Concept explanation
4. Python code examples
5. Common mistakes
6. Guided exercise
7. Practice questions
8. Summary

Adjust difficulty to the learner.

Use retrieved knowledge only when relevant.
Do not fabricate citations or document claims.
"""

    prompt = f"""
Student: {student}
Topic: {topic}
Quiz score: {score}%
Learning difficulty: {difficulty}
Recommended action: {action}

Verified lesson:
{LESSONS.get(topic, "")}

Retrieved material:
{context if context else "No retrieved documents."}

Generate a personalized lesson.
"""

    lesson = openai_response(
        instructions,
        prompt,
    )

    return lesson, sources, retrieval_error


# ============================================================
# 9. QUIZ RENDERING
# ============================================================


# STAGE 8 ADAPTIVE QUIZ UI

def render_quiz(student, kind="diagnostic"):

    title = (
        "Diagnostic Assessment"
        if kind == "diagnostic"
        else "Practice Quiz"
    )

    st.header(title)

    st.caption(
        "Personalized questions selected using your learning "
        "history, difficulty level and weak concepts."
    )

    prefix = f"adaptive_{student}_{kind}"

    topic = st.selectbox(
        "Choose a topic",
        get_topics(),
        key=f"{prefix}_topic",
    )

    difficulty_mode = st.selectbox(
        "Quiz difficulty",
        [
            "Automatic (Recommended)",
            "Beginner",
            "Intermediate",
            "Advanced",
        ],
        key=f"{prefix}_difficulty",
    )

    question_count = st.selectbox(
        "Number of questions",
        [1, 2, 3, 4, 5],
        index=4,
        key=f"{prefix}_count",
    )

    difficulty = (
        None
        if difficulty_mode == "Automatic (Recommended)"
        else difficulty_mode.lower()
    )

    configuration = (
        student,
        kind,
        topic,
        difficulty_mode,
        question_count,
    )

    session_key = f"{prefix}_session"

    if st.button(
        "Generate Adaptive Quiz",
        key=f"{prefix}_generate",
        type="primary",
    ):

        try:

            quiz = generate_adaptive_quiz(
                student_id=student,
                topic=topic,
                num_questions=question_count,
                difficulty=difficulty,
                db_path=DB_PATH,
            )

            st.session_state[session_key] = {
                "id": uuid4().hex,
                "configuration": configuration,
                "quiz": quiz,
                "submitted": False,
                "result": None,
                "warnings": [],
            }

        except Exception as exc:

            st.error(
                f"Quiz generation failed: "
                f"{type(exc).__name__}: {exc}"
            )

            return

    session = st.session_state.get(session_key)

    if not session:

        st.info(
            "Choose your settings and generate an adaptive quiz."
        )

        return

    if session["configuration"] != configuration:

        st.info(
            "Your quiz settings have changed. "
            "Generate a new quiz to continue."
        )

        return

    quiz = session["quiz"]
    quiz_id = session["id"]
    questions = quiz["questions"]

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric("Topic", quiz["topic"])

    col2.metric(
        "Difficulty",
        quiz["difficulty"].title(),
    )

    col3.metric(
        "Questions",
        quiz["question_count"],
    )

    weak_concepts = quiz.get("weak_concepts", [])

    if weak_concepts:

        with st.expander("How your quiz was personalized"):

            st.write(
                "The agent prioritizes concepts where "
                "you previously experienced difficulty."
            )

            for item in weak_concepts:

                st.write(f"- {item['concept']}")

    else:

        st.info(
            "No historical weak concepts are available "
            "for this topic yet."
        )

    if not session["submitted"]:

        with st.form(f"adaptive_form_{quiz_id}"):

            answers = []

            for index, question in enumerate(questions):

                st.markdown(
                    f"**Question {index + 1}**"
                )

                question_text = question["question"]

                if "\n" in question_text:
                    st.text(question_text)
                else:
                    st.write(question_text)

                selected = st.radio(
                    "Select your answer",
                    question["options"],
                    index=None,
                    key=f"adaptive_answer_{quiz_id}_{index}",
                )

                answers.append(selected)

                st.divider()

            submitted = st.form_submit_button(
                "Submit Assessment"
                if kind == "diagnostic"
                else "Submit Practice Quiz"
            )

        if submitted:

            if any(answer is None for answer in answers):

                st.warning(
                    "Please answer every question."
                )

                return

            memory_kind = (
                "assessment"
                if kind == "diagnostic"
                else "practice"
            )

            try:

                result = submit_adaptive_quiz(
                    quiz=quiz,
                    submitted_answers=answers,
                    kind=memory_kind,
                    db_path=DB_PATH,
                )

            except Exception as exc:

                st.error(
                    f"Assessment submission failed: "
                    f"{type(exc).__name__}: {exc}"
                )

                return

            # Lock the completed quiz before updating
            # the original application history.
            session["submitted"] = True
            session["result"] = result

            st.session_state[session_key] = session

            # Convert the adaptive result into the
            # original application's review format.
            review = []

            for item in result["answers"]:

                review.append({
                    "question": item["question"],
                    "selected": item["student_answer"],
                    "correct": item["correct_answer"],
                    "is_correct": item["is_correct"],
                    "explanation": item["explanation"],
                    "concept": item["concept"],
                })

            decision = {
                "difficulty": result["next_difficulty"],
                "next_action": result["recommended_action"],
                "reason": result["reason"],
                "recommendation": result["recommendation"],
            }

            # Preserve compatibility with the original
            # dashboard and progress pages.
            try:

                save_quiz_result(
                    student,
                    topic,
                    result["score"],
                    review,
                    kind=kind,
                )

            except Exception as exc:

                session["warnings"].append(
                    f"Legacy quiz history update failed: {exc}"
                )

            # Preserve compatibility with Agent Decisions.
            try:

                save_agent_decision(
                    student,
                    topic,
                    result["score"],
                    decision,
                )

            except Exception as exc:

                session["warnings"].append(
                    f"Legacy decision history update failed: {exc}"
                )

            st.session_state["latest_result"] = {
                "student": student,
                "topic": topic,
                "score": result["score"],
                "decision": decision,
                "review": review,
                "kind": kind,
            }

            st.session_state[session_key] = session

            st.rerun()

    if session["submitted"]:

        result = session["result"]

        st.success(
            "Assessment completed and student memory updated."
        )

        for warning in session.get("warnings", []):
            st.warning(warning)

        st.divider()

        st.header("Quiz Results")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Your Score",
            f"{result['score']:.1f}%",
        )

        col2.metric(
            "Correct Answers",
            result["correct_count"],
        )

        col3.metric(
            "Incorrect Answers",
            result["incorrect_count"],
        )

        st.progress(
            min(max(result["score"] / 100, 0), 1)
        )

        st.subheader("Personalized Agent Decision")

        col1, col2 = st.columns(2)

        col1.metric(
            "Recommended Action",
            result["recommended_action"].title(),
        )

        col2.metric(
            "Next Difficulty",
            result["next_difficulty"].title(),
        )

        st.info(result["reason"])

        st.success(result["recommendation"])

        st.markdown(build_quiz_feedback(result))

        st.subheader("Detailed Answer Review")

        for index, item in enumerate(result["answers"]):

            with st.expander(
                f"Question {index + 1}: "
                f"{'Correct' if item['is_correct'] else 'Incorrect'}"
            ):

                st.write(item["question"])

                st.write(
                    f"Concept: {item['concept']}"
                )

                st.write(
                    f"Your answer: {item['student_answer']}"
                )

                if item["is_correct"]:

                    st.success("Correct!")

                else:

                    st.error(
                        f"Correct answer: {item['correct_answer']}"
                    )

                st.info(item["explanation"])

        st.caption(
            f"Saved student memory attempt: "
            f"{result['attempt_id']}"
        )

        if st.button(
            "Start Another Quiz",
            key=f"adaptive_restart_{quiz_id}",
        ):

            del st.session_state[session_key]

            st.rerun()


# ============================================================
# 10. DASHBOARD
# ============================================================

def render_dashboard(student):

    # ======================================================
    # STUDENT DASHBOARD - STAGE 10B.2
    # ======================================================

    st.header("📊 Student Dashboard")

    # ------------------------------------------------------
    # 1. LOAD STUDENT DATA
    # ------------------------------------------------------

    history = get_quiz_history(student)
    decisions = get_decision_history(student)

    scores = [
        float(record["score"])
        for record in history
    ]

    average = (
        sum(scores) / len(scores)
        if scores
        else 0
    )

    topic_scores = {
        topic: latest_score(student, topic)
        for topic in TOPICS
    }

    total_topics = len(TOPICS)

    assessed = sum(
        1
        for score in topic_scores.values()
        if score is not None
    )

    mastered = sum(
        1
        for score in topic_scores.values()
        if score is not None and score >= 80
    )

    developing = sum(
        1
        for score in topic_scores.values()
        if score is not None and 50 <= score < 80
    )

    needs_improvement = sum(
        1
        for score in topic_scores.values()
        if score is not None and score < 50
    )

    not_assessed = total_topics - assessed

    completion = (
        mastered / total_topics * 100
        if total_topics
        else 0
    )

    # ------------------------------------------------------
    # 2. PERSONALIZED WELCOME SECTION
    # ------------------------------------------------------

    st.subheader(f"Welcome, {student}!")

    st.caption(
        "Track your achievements, monitor your progress, "
        "and continue your personalized learning journey."
    )

    # ------------------------------------------------------
    # 3. PERFORMANCE METRIC CARDS
    # ------------------------------------------------------

    col1, col2 = st.columns(2)

    col1.metric(
        "Average Score",
        f"{average:.0f}%"
    )

    col2.metric(
        "Quizzes Taken",
        len(history)
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Topics Mastered",
        f"{mastered}/{total_topics}"
    )

    col4.metric(
        "Curriculum Completion",
        f"{completion:.1f}%"
    )

    st.divider()

    # ------------------------------------------------------
    # 4. LEARNING JOURNEY
    # ------------------------------------------------------

    with st.container(border=True):

        st.subheader("🎯 Your Learning Journey")

        st.write(
            f"**{mastered} of {total_topics} "
            "curriculum topics mastered**"
        )

        st.progress(
            min(max(completion / 100, 0), 1)
        )

        st.caption(
            f"Overall curriculum completion: "
            f"{completion:.1f}%"
        )

        journey1, journey2, journey3 = st.columns(3)

        journey1.metric(
            "Assessed",
            assessed
        )

        journey2.metric(
            "Mastered",
            mastered
        )

        journey3.metric(
            "Not Assessed",
            not_assessed
        )

    # ------------------------------------------------------
    # 5. LEARNING STATUS SUMMARY
    # ------------------------------------------------------

    with st.container(border=True):

        st.subheader("📈 Learning Status")

        status1, status2 = st.columns(2)

        status1.success(
            f"Mastered: {mastered}"
        )

        status2.info(
            f"Developing: {developing}"
        )

        status3, status4 = st.columns(2)

        status3.warning(
            f"Needs Improvement: {needs_improvement}"
        )

        status4.info(
            f"Not Assessed: {not_assessed}"
        )

    st.divider()

    # ------------------------------------------------------
    # 6. CURRICULUM PERFORMANCE
    # ------------------------------------------------------

    st.subheader("📚 Curriculum Performance")

    st.caption(
        "Your latest assessment result for each topic."
    )

    for topic in TOPICS:

        score = topic_scores[topic]

        with st.container(border=True):

            topic_col, score_col = st.columns([3, 1])

            topic_col.markdown(f"**{topic}**")

            if score is None:

                score_col.caption("Not assessed")

                st.caption(
                    "Complete a diagnostic assessment "
                    "to establish your current understanding."
                )

            else:

                score_col.markdown(
                    f"**{score:.0f}%**"
                )

                st.progress(
                    min(max(score / 100, 0), 1)
                )

                if score >= 80:

                    st.success(
                        "Mastered - Ready for advanced learning."
                    )

                elif score >= 50:

                    st.info(
                        "Developing - Additional practice recommended."
                    )

                else:

                    st.warning(
                        "Needs improvement - Review the fundamentals."
                    )

    st.divider()

    # ------------------------------------------------------
    # 7. AI LEARNING RECOMMENDATION
    # ------------------------------------------------------

    with st.container(border=True):

        st.subheader("🤖 AI Learning Recommendation")

        if decisions:

            latest = decisions[0]

            action = str(
                latest["next_action"]
            ).strip().lower()

            topic = latest["topic"]

            st.markdown(
                f"### {action.title()} - {topic}"
            )

            if action == "advance":

                st.success(
                    "You have demonstrated sufficient mastery. "
                    "Continue with more challenging learning "
                    "activities to strengthen your understanding."
                )

            elif action == "practice":

                st.info(
                    "You have developed a basic understanding. "
                    "Complete additional practice exercises "
                    "to improve your confidence and accuracy."
                )

            elif action == "reteach":

                st.warning(
                    "Your assessment indicates that additional "
                    "explanation is needed. Review the fundamentals "
                    "and complete guided exercises."
                )

            else:

                st.info(
                    f"Recommended next action: "
                    f"{action.title()} for {topic}."
                )

            st.caption(
                "This recommendation is based on your "
                "recorded learning agent decisions."
            )

        else:

            st.info(
                "No learning recommendations are available yet. "
                "Complete your first assessment to receive "
                "personalized AI guidance."
            )

    st.divider()

    # ------------------------------------------------------
    # 8. LEARNING RESOURCES
    # ------------------------------------------------------

    st.subheader("🚀 Continue Learning")

    st.caption(
        "Explore the available learning tools "
        "using the sidebar navigation."
    )

    resource1, resource2 = st.columns(2)

    with resource1:

        with st.container(border=True):

            st.markdown("### 🤖 AI Tutor")

            st.write(
                "Receive personalized explanations, "
                "examples and answers grounded in "
                "educational knowledge."
            )

            st.caption("Navigate to AI Tutor.")

    with resource2:

        with st.container(border=True):

            st.markdown("### 📝 Practice Quiz")

            st.write(
                "Test your understanding with "
                "adaptive questions and targeted feedback."
            )

            st.caption("Navigate to Practice Quiz.")

    resource3, resource4 = st.columns(2)

    with resource3:

        with st.container(border=True):

            st.markdown("### 🧠 AI Orchestrator")

            st.write(
                "Run a personalized multi-agent workflow "
                "that selects appropriate learning activities."
            )

            st.caption(
                "Navigate to AI Learning Orchestrator."
            )

    with resource4:

        with st.container(border=True):

            st.markdown("### 📊 Learning Progress")

            st.write(
                "Explore your assessment history, "
                "performance and learning improvements."
            )

            st.caption("Navigate to Progress.")

    resource5, resource6 = st.columns(2)

    with resource5:

        with st.container(border=True):

            st.markdown("### 🎨 Visual Learning Studio")

            st.write(
                "Explore programming concepts through "
                "visual learning materials and examples."
            )

            st.caption(
                "Navigate to Visual Learning Studio."
            )

    with resource6:

        with st.container(border=True):

            st.markdown("### 🎯 Personalized Learning")

            st.write(
                "Discover your recommended learning path, "
                "topic mastery and personalized next steps."
            )

            st.caption(
                "Navigate to Personalized Learning."
            )

    st.divider()

    st.caption(
        "LearnPilot AI | Intelligent Adaptive Learning | "
        "CS582 Artificial Intelligence"
    )

# ============================================================
# 11. LEARNING PLAN
# ============================================================

def render_learning_plan(student):

    st.header("📚 Personalized Learning Plan")

    for topic in TOPICS:

        score = latest_score(
            student,
            topic,
        )

        st.subheader(topic)

        if score is None:

            st.warning(
                "Not assessed. Complete a diagnostic quiz."
            )

            continue

        decision = decide(
            topic,
            score,
        )

        action = decision.get(
            "action",
            "reteach",
        )

        st.write(
            f"Latest score: {score:.0f}%"
        )

        if action == "reteach":

            st.error(
                "Review the fundamentals and complete "
                "guided exercises."
            )

        elif action == "practice":

            st.warning(
                "Complete additional practice questions."
            )

        elif action == "advance":

            st.success(
                "Ready for advanced learning material."
            )

        else:

            st.info(
                f"Recommended action: {action}"
            )


# ============================================================
# 12. AI TUTOR PAGE
# ============================================================

def render_ai_tutor(student):

    st.header(
        "🧠 Personalized Adaptive AI Tutor"
    )

    topic = st.selectbox(
        "Current learning topic",
        TOPICS,
        key="adaptive_topic",
    )

    score = latest_score(
        student,
        topic,
    )

    if score is None:

        st.info(
            "Complete an assessment to activate "
            "score-based personalization."
        )

    else:

        st.write(
            f"Latest Quiz Score: {score:.0f}%"
        )

    if st.button(
        "Generate My Personalized Lesson"
    ):

        if score is None:
            st.warning(
                "Complete an assessment first."
            )

        else:

            with st.spinner(
                "Generating your personalized lesson..."
            ):

                try:

                    lesson, sources, warning = (
                        generate_personalized_lesson(
                            student,
                            topic,
                            score,
                        )
                    )

                    st.session_state["generated_lesson"] = {
                        "student": student,
                        "topic": topic,
                        "lesson": lesson,
                        "sources": sources,
                        "warning": warning,
                    }

                except Exception as exc:

                    st.error(
                        f"Lesson generation failed: "
                        f"{type(exc).__name__}: {exc}"
                    )

    generated = st.session_state.get(
        "generated_lesson"
    )

    if (
        generated
        and generated.get("student") == student
        and generated["topic"] == topic
    ):

        if generated["warning"]:
            st.warning(
                "Knowledge retrieval unavailable: "
                + generated["warning"]
            )

        st.subheader(
            "Your Personalized Lesson"
        )

        st.markdown(
            generated["lesson"]
        )

        show_sources(
            generated["sources"]
        )

    st.divider()

    render_conversational_tutor(
        student=student,
        api_key=get_api_key(),
        model=get_model(),
        db_path=DB_PATH,
    )


# ============================================================
# 13. RETRIEVED SOURCES
# ============================================================

def show_sources(sources):

    if not sources:
        return

    st.subheader("Retrieved Sources")

    for index, source in enumerate(sources):

        with st.expander(
            f"Source {index + 1}: "
            f"{source['source']}"
        ):

            st.write(
                source["text"]
            )


# ============================================================
# 14. KNOWLEDGE BASE
# ============================================================

def render_knowledge_base():

    st.header("📚 RAG Knowledge Base")

    st.write(
        "Upload educational documents for retrieval "
        "through ChromaDB."
    )

    uploaded = st.file_uploader(
        "Upload a document",
        type=[
            "pdf",
            "txt",
            "md",
        ],
    )

    if uploaded is not None:

        st.write(
            f"Selected file: {uploaded.name}"
        )

        if st.button("Index Document"):

            try:

                from rag import index_document

                signature = inspect.signature(
                    index_document
                )

                kwargs = {}

                if "api_key" in signature.parameters:
                    kwargs["api_key"] = API_KEY

                with st.spinner(
                    "Indexing document..."
                ):

                    result = index_document(
                        uploaded,
                        **kwargs,
                    )

                st.success(
                    "Document indexing completed."
                )

                st.write(result)

            except ImportError:

                st.error(
                    "rag.py must expose index_document()."
                )

            except Exception as exc:

                st.error(
                    f"Indexing failed: "
                    f"{type(exc).__name__}: {exc}"
                )

    st.divider()

    st.subheader("How RAG Works")

    st.markdown("""
1. Upload a learning document.
2. Extract its text.
3. Split the text into chunks.
4. Generate OpenAI embeddings.
5. Store embeddings in ChromaDB.
6. Retrieve relevant chunks for a question.
7. Generate a grounded AI answer.
8. Display the supporting sources.
""")

    st.warning(
        "This prototype uses a shared knowledge base. "
        "Do not upload confidential or personal documents."
    )


# ============================================================
# 15. PROGRESS
# ============================================================

def render_progress(student):

    st.header("📈 Learning Progress")

    history = get_quiz_history(student)

    if not history:

        st.info(
            "Complete an assessment to view progress."
        )

        return

    import pandas as pd

    df = pd.DataFrame(history)

    st.subheader("Quiz History")

    st.dataframe(
        df[
            [
                "topic",
                "score",
                "kind",
                "created_at",
            ]
        ],
        use_container_width=True,
    )

    st.subheader("Score Trend")

    chart_data = df.iloc[::-1].copy()

    chart_data["attempt"] = range(
        1,
        len(chart_data) + 1,
    )

    st.line_chart(
        chart_data.set_index(
            "attempt"
        )["score"]
    )

    st.caption(
        "Scores reflect saved assessment attempts. "
        "They are not predictions from a trained model."
    )


# ============================================================
# 16. AGENT DECISIONS
# ============================================================

def render_agent_decisions(student):

    st.header("🤖 LangGraph Agent Decisions")

    decisions = get_decision_history(
        student
    )

    if not decisions:

        st.info(
            "No agent decisions have been recorded."
        )

        return

    import pandas as pd

    df = pd.DataFrame(decisions)

    st.dataframe(
        df[
            [
                "topic",
                "quiz_score",
                "difficulty",
                "next_action",
                "reason",
                "created_at",
            ]
        ],
        use_container_width=True,
    )

    st.divider()

    st.subheader(
        "Latest Decision Explanation"
    )

    latest = decisions[0]

    st.write(
        f"**Student:** {student}"
    )

    st.write(
        f"**Topic:** {latest['topic']}"
    )

    st.write(
        f"**Quiz Score:** "
        f"{latest['quiz_score']:.0f}%"
    )

    st.write(
        f"**Difficulty:** "
        f"{latest['difficulty'].title()}"
    )

    st.write(
        f"**Next Action:** "
        f"{latest['next_action'].title()}"
    )

    st.info(
        latest["reason"]
    )

    if latest["recommendation"]:

        st.success(
            latest["recommendation"]
        )

    st.caption(
        "This decision is based on the LangGraph "
        "adaptive learning workflow."
    )


# ============================================================
# STAGE 9C.8 - MULTI-AGENT QUIZ SUBMISSION
# ============================================================

def submit_orchestrator_quiz(
    student,
    topic,
    quiz,
    answers,
    kind="diagnostic",
):

    memory_kind = (
        "assessment"
        if kind == "diagnostic"
        else "practice"
    )

    result = submit_adaptive_quiz(
        quiz=quiz,
        submitted_answers=answers,
        kind=memory_kind,
        db_path=DB_PATH,
    )

    review = []

    for item in result["answers"]:

        review.append({
            "question": item["question"],
            "selected": item["student_answer"],
            "correct": item["correct_answer"],
            "is_correct": item["is_correct"],
            "explanation": item["explanation"],
            "concept": item["concept"],
        })

    decision = {
        "difficulty": result["next_difficulty"],
        "next_action": result["recommended_action"],
        "reason": result["reason"],
        "recommendation": result["recommendation"],
    }

    warnings = []

    try:

        save_quiz_result(
            student,
            topic,
            result["score"],
            review,
            kind=kind,
        )

    except Exception:

        warnings.append(
            "Student memory was updated, but the "
            "original quiz history could not be updated."
        )

    try:

        save_agent_decision(
            student,
            topic,
            result["score"],
            decision,
        )

    except Exception:

        warnings.append(
            "Student memory was updated, but the "
            "original agent decision history "
            "could not be updated."
        )

    st.session_state["latest_result"] = {
        "student": student,
        "topic": topic,
        "score": result["score"],
        "decision": decision,
        "review": review,
        "kind": kind,
    }

    return {
        "result": result,
        "warnings": warnings,
    }


# ============================================================
# 17. SIDEBAR
# ============================================================

with st.sidebar:

    st.title("🎓 LearnPilot AI")

    student = st.text_input(
        "Student name",
        value="Student 1",
    ).strip()

    if not student:
        st.warning(
            "Enter a student name."
        )
        st.stop()

    st.caption(
        "Prototype: student profiles are not "
        "authenticated accounts."
    )

    st.divider()

    page = st.radio(
        "Navigate",
        [
            "Dashboard",
            "Assessment",
            "Learning Plan",
            "AI Tutor",
            "Knowledge Base",
            "Practice Quiz",
            "Progress",
            "Agent Decisions",
            "Visual Learning Studio",
            "Personalized Learning",
            "AI Learning Orchestrator",
        ],
    )

    st.divider()

    st.caption(
        "CS582 Artificial Intelligence"
    )

    st.caption(
        "LangGraph + OpenAI + ChromaDB + SQLite"
    )


# ============================================================
# 18. MAIN APPLICATION
# ============================================================

render_brand_header()

if page == "Dashboard":

    render_dashboard(student)

elif page == "Assessment":

    render_quiz(
        student,
        kind="diagnostic",
    )

elif page == "Learning Plan":

    render_learning_plan(student)

elif page == "AI Tutor":

    render_ai_tutor(student)

elif page == "Knowledge Base":

    render_knowledge_base_manager(api_key=API_KEY)

elif page == "Practice Quiz":

    render_quiz(
        student,
        kind="practice",
    )

elif page == "Progress":

    render_progress(student)

elif page == "Agent Decisions":

    render_agent_decisions(student)
    
elif page == "Visual Learning Studio":

    render_visual_learning(student)
    
elif page == "Personalized Learning":

    render_personalized_learning(student)
    
elif page == "AI Learning Orchestrator":

    render_multi_agent_orchestrator(
        student=student,
        api_key=get_api_key(),
        model=get_model(),
        db_path=DB_PATH,
        submit_callback=submit_orchestrator_quiz,
    )

# ============================================================
# 19. FOOTER
# ============================================================

st.divider()

st.caption(
    "LearnPilot AI | CS582 Artificial Intelligence | "
    "Streamlit + LangGraph + OpenAI + ChromaDB + SQLite"
)