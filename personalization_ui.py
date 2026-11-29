
"""Personalized Learning interface for LearnPilot AI 2.0.

Stage 8: Mastery dashboard, personalized recommendations,
prerequisite-aware roadmaps and historical weakness analysis.
"""

import streamlit as st

from personalization_agent import run_personalization_agent


# ============================================================
# 1. DISPLAY CONFIGURATION
# ============================================================

STATUS_LABELS = {
    "not_assessed": "⚪ Not Assessed",
    "needs_improvement": "🔴 Needs Improvement",
    "developing": "🟠 Developing",
    "mastered": "🟢 Mastered",
}

ACTION_LABELS = {
    "diagnostic_assessment": "Complete Diagnostic Assessment",
    "reteach": "Review Fundamental Concepts",
    "practice": "Complete Additional Practice",
    "advance": "Explore Advanced Concepts",
}


# ============================================================
# 2. FORMAT HELPERS
# ============================================================

def format_score(score):

    if score is None:
        return "Not assessed"

    return f"{score:.1f}%"


def format_action(action):

    return ACTION_LABELS.get(
        action,
        action.replace("_", " ").title(),
    )


def format_status(status):

    return STATUS_LABELS.get(
        status,
        status.replace("_", " ").title(),
    )


# ============================================================
# 3. STUDENT SUMMARY
# ============================================================

def render_student_summary(result):

    st.subheader("📊 Learning Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Modules",
        result["total_topics"],
    )

    col2.metric(
        "Assessed Modules",
        result["assessed_topics"],
    )

    col3.metric(
        "Mastered Modules",
        result["mastered_topics"],
    )

    col4.metric(
        "Curriculum Completion",
        f'{result["completion_percentage"]:.1f}%',
    )

    st.progress(
        result["completion_percentage"] / 100
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Needs Improvement",
        result["weak_topics"],
    )

    col2.metric(
        "Developing",
        result["developing_topics"],
    )

    col3.metric(
        "Not Assessed",
        result["unassessed_topics"],
    )

    st.caption(
        "Completion represents the percentage of curriculum "
        "modules classified as mastered."
    )


# ============================================================
# 4. NEXT LEARNING RECOMMENDATION
# ============================================================

def render_next_recommendation(result):

    st.subheader("🎯 Your Recommended Next Step")

    recommendation = result["next_recommendation"]

    if result["curriculum_complete"]:

        st.success(
            "Congratulations! You have achieved estimated "
            "mastery across all curriculum modules."
        )

        st.info(
            "Continue practicing advanced programming "
            "concepts to maintain your understanding."
        )

        return

    if recommendation is None:

        st.warning(
            "No eligible learning recommendation "
            "is currently available."
        )

        return

    with st.container(border=True):

        st.markdown(
            f'### {recommendation["topic"]}'
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Estimated Mastery",
            format_score(
                recommendation["mastery_score"]
            ),
        )

        col2.metric(
            "Recommended Difficulty",
            recommendation["difficulty"].title(),
        )

        col3.metric(
            "Prerequisites",
            "Satisfied" if recommendation["ready"]
            else "Incomplete",
        )

        st.info(
            format_action(
                recommendation["action"]
            )
        )

        st.write(recommendation["reason"])

        st.markdown("**Learning Objectives**")

        for objective in recommendation["objectives"]:
            st.markdown(f"- {objective}")

        st.markdown("**Recommended Resources**")

        for resource in recommendation["resources"]:
            st.markdown(f"- {resource}")

        st.caption(
            "Use the sidebar to open the recommended resource."
        )


# ============================================================
# 5. MODULE MASTERY DASHBOARD
# ============================================================

def render_mastery_dashboard(result):

    st.subheader("📈 Individual Module Mastery")

    profile = result["mastery_profile"]

    for topic, item in profile.items():

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.markdown(f"**{topic}**")

                st.caption(
                    format_status(
                        item["mastery_status"]
                    )
                )

            with col2:

                st.markdown(
                    f'**{format_score(item["mastery_score"])}**'
                )

            mastery = item["mastery_score"]

            st.progress(
                mastery / 100
                if mastery is not None
                else 0.0
            )

            if item["attempts"]:

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Attempts",
                    item["attempts"],
                )

                c2.metric(
                    "Latest",
                    format_score(item["latest_score"]),
                )

                c3.metric(
                    "Average",
                    format_score(item["average_score"]),
                )

                c4.metric(
                    "Best",
                    format_score(item["best_score"]),
                )

                improvement = item["improvement"]

                if improvement is not None:

                    st.caption(
                        f"Improvement since first attempt: "
                        f"{improvement:+.1f} percentage points"
                    )

            else:

                st.caption(
                    "Complete an assessment to establish "
                    "your initial mastery score."
                )


# ============================================================
# 6. PERSONALIZED LEARNING ROADMAP
# ============================================================

def render_learning_roadmap(result):

    st.subheader("🗺️ Personalized Learning Roadmap")

    st.caption(
        "Recommendations are based on historical performance "
        "and curriculum prerequisite relationships."
    )

    for index, item in enumerate(
        result["roadmap"],
        start=1,
    ):

        topic = item["topic"]

        with st.expander(
            f'{index}. {topic} — '
            f'{format_status(item["status"])}',
            expanded=False,
        ):

            col1, col2 = st.columns(2)

            col1.metric(
                "Mastery",
                format_score(item["mastery_score"]),
            )

            col2.metric(
                "Difficulty",
                item["difficulty"].title(),
            )

            if item["ready"]:

                st.success(
                    "All prerequisite requirements satisfied."
                )

            else:

                st.warning(
                    "Prerequisite mastery has not yet "
                    "been demonstrated."
                )

                st.markdown(
                    "**Recommended prerequisite review:**"
                )

                for prerequisite in item[
                    "missing_prerequisites"
                ]:

                    st.markdown(f"- {prerequisite}")

            st.markdown("**Module Recommendation**")

            st.write(
                format_action(item["action"])
            )

            st.write(item["reason"])

            st.markdown("**Learning Objectives**")

            for objective in item["objectives"]:

                st.markdown(f"- {objective}")

            st.markdown("**Recommended Resources**")

            for resource in item["resources"]:

                st.markdown(f"- {resource}")

            if not item["ready"]:

                st.caption(
                    "This module remains accessible, but "
                    "the agent prioritizes prerequisite review."
                )


# ============================================================
# 7. HISTORICAL WEAKNESS ANALYSIS
# ============================================================

def render_weakness_analysis(result):

    st.subheader("🧠 Historical Weakness Analysis")

    st.caption(
        "Historical mistakes may already have been resolved. "
        "Use this information to guide revision rather than "
        "assuming a concept is still misunderstood."
    )

    found_weaknesses = False

    for topic, item in result[
        "mastery_profile"
    ].items():

        weaknesses = item[
            "historical_weak_concepts"
        ]

        if not weaknesses:
            continue

        found_weaknesses = True

        with st.expander(
            f"{topic} — "
            f"{len(weaknesses)} historical weak concepts"
        ):

            rows = []

            for weakness in weaknesses:

                rows.append({
                    "Concept": weakness["concept"],
                    "Total Answers": weakness["total_answers"],
                    "Incorrect Answers": weakness["mistakes"],
                    "Historical Error Rate": (
                        f'{weakness["error_rate"]:.1f}%'
                    ),
                })

            st.dataframe(
                rows,
                use_container_width=True,
                hide_index=True,
            )

            for weakness in weaknesses:

                st.markdown(
                    f'**{weakness["concept"]}**'
                )

                st.progress(
                    weakness["error_rate"] / 100
                )

                st.caption(
                    f'{weakness["mistakes"]} incorrect '
                    f'out of {weakness["total_answers"]} '
                    f'historical answers.'
                )

    if not found_weaknesses:

        st.info(
            "No historical incorrect answers are "
            "currently recorded for this student."
        )


# ============================================================
# 8. MASTERY EXPLANATION
# ============================================================

def render_mastery_explanation():

    with st.expander(
        "ℹ️ How does the Personalization Agent work?"
    ):

        st.markdown("""
        LearnPilot AI analyzes assessment history to
        estimate student mastery.

        **Mastery calculation:**

        - Latest assessment score: 60%
        - Historical average score: 30%
        - Best historical score: 10%

        **Mastery classifications:**

        - Below 60%: Needs Improvement
        - 60% to below 80%: Developing
        - 80% and above: Mastered
        - No recorded attempts: Not Assessed

        The agent also evaluates prerequisite modules
        before recommending the next learning activity.

        Mastery scores are heuristic estimates based
        on available assessment evidence.
        """)

        st.caption(
            "The Personalization Agent operates using "
            "persistent student memory and structured "
            "curriculum rules. It does not require an "
            "additional OpenAI API request."
        )


# ============================================================
# 9. MAIN PERSONALIZED LEARNING PAGE
# ============================================================

def render_personalized_learning(student):

    st.header("🎯 Personalized Learning")

    st.caption(
        "An intelligent learning roadmap adapted to "
        "your performance, progress and learning history."
    )

    st.info(f"Active student: {student}")

    if not student or not student.strip():

        st.warning(
            "Enter a student name to continue."
        )

        return

    try:

        result = run_personalization_agent(
            student
        )

    except Exception as exc:

        st.error(
            f"Unable to generate personalized learning "
            f"recommendations: {exc}"
        )

        return

    render_student_summary(result)

    st.divider()

    render_next_recommendation(result)

    st.divider()

    tab1, tab2, tab3 = st.tabs([
        "📈 Module Mastery",
        "🗺️ Learning Roadmap",
        "🧠 Historical Weaknesses",
    ])

    with tab1:

        render_mastery_dashboard(result)

    with tab2:

        render_learning_roadmap(result)

    with tab3:

        render_weakness_analysis(result)

    st.divider()

    render_mastery_explanation()
