
"""Personalized learning recommendations for LearnPilot AI 2.0.

Stage 8: Historical mastery, prerequisite awareness,
weakness detection and adaptive learning roadmaps.
"""

from curriculum import (
    get_topics,
    get_prerequisites,
    get_learning_objectives,
)

from student_memory import (
    get_student_progress,
    get_weak_concepts,
    validate_student,
)


# ============================================================
# 1. MASTERY CONFIGURATION
# ============================================================

MASTERY_THRESHOLD = 80.0
DEVELOPING_THRESHOLD = 60.0

LATEST_WEIGHT = 0.60
AVERAGE_WEIGHT = 0.30
BEST_WEIGHT = 0.10


# ============================================================
# 2. MASTERY CALCULATION
# ============================================================

def calculate_mastery(progress):
    """Calculate mastery using historical performance."""

    if not progress["attempts"]:
        return None

    mastery = (
        progress["latest_score"] * LATEST_WEIGHT
        + progress["average_score"] * AVERAGE_WEIGHT
        + progress["best_score"] * BEST_WEIGHT
    )

    return round(mastery, 2)


def classify_mastery(mastery):
    """Classify a student's estimated topic mastery."""

    if mastery is None:
        return "not_assessed"

    if mastery >= MASTERY_THRESHOLD:
        return "mastered"

    if mastery >= DEVELOPING_THRESHOLD:
        return "developing"

    return "needs_improvement"


# ============================================================
# 3. LEARNING ACTIONS
# ============================================================

def determine_learning_action(status):

    actions = {
        "not_assessed": "diagnostic_assessment",
        "needs_improvement": "reteach",
        "developing": "practice",
        "mastered": "advance",
    }

    return actions[status]


def determine_difficulty(status):

    levels = {
        "not_assessed": "beginner",
        "needs_improvement": "beginner",
        "developing": "intermediate",
        "mastered": "advanced",
    }

    return levels[status]


# ============================================================
# 4. STUDENT MASTERY PROFILE
# ============================================================

def build_mastery_profile(student_id, db_path=None):

    student_id = validate_student(student_id)

    progress = get_student_progress(
        student_id,
        db_path=db_path,
    )

    profile = {}

    for item in progress:

        topic = item["topic"]

        mastery = calculate_mastery(item)
        status = classify_mastery(mastery)

        weak_concepts = get_weak_concepts(
            student_id,
            topic,
            db_path=db_path,
        )

        profile[topic] = {
            **item,
            "mastery_score": mastery,
            "mastery_status": status,
            "recommended_action": (
                determine_learning_action(status)
            ),
            "recommended_difficulty": (
                determine_difficulty(status)
            ),
            "historical_weak_concepts": weak_concepts,
        }

    return profile


# ============================================================
# 5. PREREQUISITE ANALYSIS
# ============================================================

def find_missing_prerequisites(topic, profile):
    """Identify prerequisites without demonstrated mastery."""

    missing = []

    for prerequisite in get_prerequisites(topic):

        status = profile[prerequisite]["mastery_status"]

        if status != "mastered":
            missing.append(prerequisite)

    return missing


# ============================================================
# 6. LEARNING RESOURCE RECOMMENDATIONS
# ============================================================

def recommend_resources(action):

    resources = {
        "diagnostic_assessment": [
            "Assessment",
            "AI Tutor",
            "Visual Learning Studio",
        ],
        "reteach": [
            "AI Tutor",
            "Visual Learning Studio",
            "Knowledge Base",
            "Assessment",
        ],
        "practice": [
            "Practice Quiz",
            "AI Tutor",
            "Visual Learning Studio",
        ],
        "advance": [
            "AI Tutor",
            "Visual Learning Studio",
            "Practice Quiz",
        ],
    }

    return resources[action]


# ============================================================
# 7. RECOMMENDATION EXPLANATIONS
# ============================================================

def build_reason(item):

    topic = item["topic"]
    mastery = item["mastery_score"]
    status = item["mastery_status"]

    if status == "not_assessed":
        return (
            f"You have not completed an assessment "
            f"for {topic}. Establish your current "
            f"understanding before advancing."
        )

    if status == "needs_improvement":
        return (
            f"Your estimated mastery of {topic} is "
            f"{mastery:.1f}%. Review foundational "
            f"concepts and complete another assessment."
        )

    if status == "developing":
        return (
            f"Your estimated mastery of {topic} is "
            f"{mastery:.1f}%. Additional practice "
            f"will help strengthen your understanding."
        )

    return (
        f"Your estimated mastery of {topic} is "
        f"{mastery:.1f}%. You are ready to explore "
        f"more challenging material."
    )


# ============================================================
# 8. ADAPTIVE LEARNING ROADMAP
# ============================================================

def build_learning_roadmap(profile):

    roadmap = []

    for topic in get_topics():

        item = profile[topic]

        missing = find_missing_prerequisites(
            topic,
            profile,
        )

        action = item["recommended_action"]
        difficulty = item["recommended_difficulty"]

        objectives = get_learning_objectives(
            topic,
            difficulty,
        )

        roadmap.append({
            "topic": topic,
            "mastery_score": item["mastery_score"],
            "status": item["mastery_status"],
            "action": action,
            "difficulty": difficulty,
            "ready": not missing,
            "missing_prerequisites": missing,
            "objectives": objectives,
            "resources": recommend_resources(action),
            "reason": build_reason(item),
            "historical_weak_concepts": (
                item["historical_weak_concepts"]
            ),
        })

    return roadmap


# ============================================================
# 9. PRIORITY RECOMMENDATION
# ============================================================

def select_next_recommendation(roadmap):
    """Prioritize eligible weak or unassessed topics."""

    priority = {
        "needs_improvement": 0,
        "developing": 1,
        "not_assessed": 2,
    }

    eligible = [
        item for item in roadmap
        if item["ready"]
        and item["status"] != "mastered"
    ]

    if not eligible:
        return None

    eligible.sort(
        key=lambda item: (
            priority[item["status"]],
            item["mastery_score"]
            if item["mastery_score"] is not None
            else 101,
        )
    )

    return eligible[0]


# ============================================================
# 10. MAIN PERSONALIZATION AGENT
# ============================================================

def run_personalization_agent(
    student_id,
    db_path=None,
):

    student_id = validate_student(student_id)

    profile = build_mastery_profile(
        student_id,
        db_path=db_path,
    )

    roadmap = build_learning_roadmap(profile)

    recommendation = select_next_recommendation(
        roadmap
    )

    total_topics = len(profile)

    mastered = sum(
        item["mastery_status"] == "mastered"
        for item in profile.values()
    )

    assessed = sum(
        item["attempts"] > 0
        for item in profile.values()
    )

    weak = sum(
        item["mastery_status"] == "needs_improvement"
        for item in profile.values()
    )

    developing = sum(
        item["mastery_status"] == "developing"
        for item in profile.values()
    )

    completion = round(
        mastered / total_topics * 100,
        2,
    ) if total_topics else 0.0

    return {
        "student_id": student_id,
        "total_topics": total_topics,
        "assessed_topics": assessed,
        "mastered_topics": mastered,
        "weak_topics": weak,
        "developing_topics": developing,
        "unassessed_topics": total_topics - assessed,
        "completion_percentage": completion,
        "curriculum_complete": (
            total_topics > 0
            and mastered == total_topics
        ),
        "mastery_profile": profile,
        "roadmap": roadmap,
        "next_recommendation": recommendation,
    }


# ============================================================
# 11. COMMAND-LINE DEMONSTRATION
# ============================================================

if __name__ == "__main__":

    import json
    import sys

    student = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "visual_beginner_test"
    )

    result = run_personalization_agent(student)

    print("=" * 60)
    print("LEARNPILOT AI - PERSONALIZATION AGENT")
    print("=" * 60)

    print(json.dumps(
        result,
        indent=2,
        ensure_ascii=False,
    ))

    print("=" * 60)
    print("Personalization Agent executed successfully.")
