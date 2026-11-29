
"""
LearnPilot AI 2.0
Integrated Visual Learning Studio
CS582 Artificial Intelligence
"""

import streamlit as st

from curriculum import get_topics

from visual_agent import (
    generate_visual_learning,
    export_visual_dot,
    get_diagram_types,
)


def render_visual_learning(student):

    student_id = student.strip()

    st.header("📊 Visual Learning Studio")

    st.caption(
        "Explore Python programming through "
        "personalized and adaptive educational diagrams."
    )

    st.info(f"Active student: {student_id}")

    first, second, third = st.columns(3)

    with first:

        topic = st.selectbox(
            "Learning Module",
            get_topics(),
            key="integrated_visual_topic",
        )

    with second:

        difficulty = st.selectbox(
            "Difficulty",
            [
                "Automatic",
                "Beginner",
                "Intermediate",
                "Advanced",
            ],
            key="integrated_visual_difficulty",
        )

    with third:

        diagram_type = st.selectbox(
            "Diagram Type",
            get_diagram_types(),
            format_func=lambda x: (
                x.replace("_", " ").title()
            ),
            key="integrated_visual_diagram",
        )

    selected_level = (
        None
        if difficulty == "Automatic"
        else difficulty.lower()
    )

    request_signature = (
        student_id,
        topic,
        difficulty,
        diagram_type,
    )

    result_key = "integrated_visual_result"
    signature_key = "integrated_visual_signature"

    if (
        st.session_state.get(signature_key)
        != request_signature
    ):

        st.session_state.pop(result_key, None)

    if st.button(
        "Generate Visual Learning Material",
        type="primary",
        key="integrated_visual_generate",
    ):

        try:

            with st.spinner(
                "Preparing personalized visual material..."
            ):

                result = generate_visual_learning(
                    student_id,
                    topic,
                    diagram_type=diagram_type,
                    difficulty=selected_level,
                )

                st.session_state[result_key] = result

                st.session_state[signature_key] = (
                    request_signature
                )

        except Exception as error:

            st.session_state.pop(result_key, None)

            st.error(
                f"Visual generation failed: {error}"
            )

    result = st.session_state.get(result_key)

    if not result:

        st.info(
            "Select a learning module and generate "
            "a visual resource to begin."
        )

        return

    st.success(
        "Visual learning material generated successfully."
    )

    st.caption(
        f"Generated resource: {result['topic']}"
    )

    first, second, third = st.columns(3)

    first.metric(
        "Difficulty",
        result["difficulty"].title(),
    )

    second.metric(
        "Assessment Score",
        (
            "Not assessed"
            if result["score"] is None
            else f"{result['score']:.0f}%"
        ),
    )

    third.metric(
        "Learning Action",
        result["guidance"][
            "recommended_action"
        ].replace("_", " ").title(),
    )

    st.divider()

    left, right = st.columns([3, 2])

    with left:

        st.subheader(
            result["diagram_type"]
            .replace("_", " ")
            .title()
        )

        st.graphviz_chart(
            result["dot"]
        )

    with right:

        st.subheader("Key Concepts")

        for concept in result["concepts"]:

            st.markdown(f"- {concept}")

        st.subheader("Python Example")

        st.code(
            result["code"],
            language="python",
        )

        st.subheader("Expected Output")

        st.code(
            result["expected_output"],
            language="text",
        )

    st.divider()

    st.subheader(
        "Personalized Learning Guidance"
    )

    st.info(
        result["guidance"]["strategy"]
    )

    st.write(
        result["guidance"]["reason"]
    )

    weak_concepts = result["guidance"][
        "weak_concepts"
    ]

    if weak_concepts:

        st.subheader("Concepts to Review")

        st.write(weak_concepts)

    exported = export_visual_dot(result)

    st.download_button(
        "Download Diagram",
        data=exported["content"],
        file_name=exported["filename"],
        mime=exported["mime"],
        key="integrated_visual_download",
    )

    st.caption(
        "Source: " + result["grounding"]
    )
