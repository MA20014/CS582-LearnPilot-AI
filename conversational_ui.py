
"""
LearnPilot AI
Stage 9B - Conversational Tutor Interface
"""

import streamlit as st

from curriculum import get_topics

from conversational_tutor import (
    ask_conversational_tutor,
    build_tutor_profile,
    get_tutor_recommendation,
    get_tutor_history,
    get_suggested_questions,
    reset_tutor_conversation,
)


def render_learning_profile(profile):

    st.subheader("Your Learning Profile")

    col1, col2, col3 = st.columns(3)

    score = profile.get("score")

    col1.metric(
        "Latest Score",
        "Not assessed" if score is None else f"{score:.0f}%"
    )

    col2.metric(
        "Learning Level",
        profile["difficulty"].title()
    )

    col3.metric(
        "Recommended Action",
        profile["action"].replace("_", " ").title()
    )

    if profile.get("reason"):
        st.info(profile["reason"])

    with st.expander("Identified Weak Concepts"):

        concepts = profile.get("weak_concepts", [])

        if not concepts:
            st.success(
                "No historical weak concepts identified."
            )
        else:
            for concept in concepts:
                st.write(concept)

    with st.expander("Previous Assessment Mistakes"):

        mistakes = profile.get("mistakes", [])

        if not mistakes:
            st.info("No previous mistakes recorded.")
        else:
            for mistake in mistakes:
                st.write(mistake)


def render_tutor_sources(sources):

    if not sources:
        st.caption(
            "No retrieved documents. "
            "The tutor uses built-in curriculum material."
        )
        return

    with st.expander("Retrieved Knowledge Sources"):

        for index, source in enumerate(sources, 1):

            if isinstance(source, dict):

                metadata = source.get("metadata") or {}

                name = (
                    source.get("source")
                    or metadata.get("source")
                    or f"Document {index}"
                )

                content = (
                    source.get("text")
                    or source.get("content")
                    or source.get("page_content")
                    or ""
                )

                st.markdown(
                    f"**Source {index}: {name}**"
                )

                st.write(content)

            else:
                st.write(source)

            st.divider()


def render_conversational_tutor(
    student,
    api_key,
    model="gpt-4.1-mini",
    db_path=None,
):

    student = student.strip()

    st.header("Conversational AI Tutor")

    st.caption(
        "Personalized tutoring powered by student memory, "
        "LangGraph, OpenAI and ChromaDB."
    )

    if not student:
        st.warning("Please enter a student name.")
        return

    topic = st.selectbox(
        "Select your learning topic",
        get_topics(),
        key=f"conversation_topic_{student}",
    )

    scope = f"{student}:{topic}"
    response_key = f"conversation_response:{scope}"

    try:

        profile = build_tutor_profile(
            student_id=student,
            topic=topic,
            db_path=db_path,
        )

        recommendation = get_tutor_recommendation(
            student_id=student,
            topic=topic,
            db_path=db_path,
        )

    except Exception as exc:

        st.error(
            f"Unable to load learning profile: "
            f"{type(exc).__name__}: {exc}"
        )

        return

    render_learning_profile(profile)

    st.subheader("Recommended Next Step")

    st.info(recommendation["message"])

    st.divider()

    st.subheader("Suggested Questions")

    suggestions = get_suggested_questions(
        topic,
        profile["difficulty"],
    )

    selected_question = st.selectbox(
        "Choose a suggested question",
        ["Write my own question"] + suggestions,
        key=f"suggestions:{scope}",
    )

    st.divider()

    st.subheader("Conversation History")

    try:

        history = get_tutor_history(
            student_id=student,
            topic=topic,
            limit=40,
            db_path=db_path,
        )

    except Exception as exc:

        st.error(
            f"Unable to retrieve conversation: {exc}"
        )

        return

    if not history:

        st.info(
            f"Welcome! Ask me anything about {topic}. "
            "I will adapt my explanations to your learning level."
        )

    for message in history:

        role = message["role"]

        with st.chat_message(role):

            st.markdown(message["content"])

    previous_response = st.session_state.get(
        response_key
    )

    if previous_response:

        st.caption(
            "Latest response grounding: "
            + previous_response.get(
                "grounding",
                "Not specified",
            )
        )

        render_tutor_sources(
            previous_response.get("sources", [])
        )

    with st.expander("Conversation Settings"):

        confirm_reset = st.checkbox(
            "Confirm clearing this topic's conversation",
            key=f"confirm_reset:{scope}",
        )

        if st.button(
            "Clear Conversation",
            key=f"reset:{scope}",
            disabled=not confirm_reset,
        ):

            try:

                reset_tutor_conversation(
                    student_id=student,
                    topic=topic,
                    db_path=db_path,
                )

                st.session_state.pop(
                    response_key,
                    None,
                )

                st.rerun()

            except Exception as exc:

                st.error(
                    f"Conversation reset failed: {exc}"
                )

    if not api_key:

        st.warning(
            "OpenAI API key is not configured. "
            "You can view your learning profile and "
            "conversation history, but cannot generate "
            "new AI responses."
        )

        return

    question = st.chat_input(
        f"Ask LearnPilot AI about {topic}...",
        key=f"chat_input:{scope}",
    )

    if selected_question != "Write my own question":

        if st.button(
            "Ask Suggested Question",
            key=f"ask_suggestion:{scope}",
        ):

            question = selected_question

    if question and question.strip():

        question = question.strip()

        with st.chat_message("user"):

            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Analyzing your learning history "
                "and generating a personalized response..."
            ):

                try:

                    result = ask_conversational_tutor(
                        student_id=student,
                        topic=topic,
                        question=question,
                        api_key=api_key,
                        model=model,
                        mode="chat",
                        db_path=db_path,
                    )

                    st.session_state[
                        response_key
                    ] = result

                    st.rerun()

                except Exception as exc:

                    st.error(
                        f"Tutor request failed: "
                        f"{type(exc).__name__}: {exc}"
                    )
