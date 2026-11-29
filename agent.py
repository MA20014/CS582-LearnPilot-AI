
"""Rule-based adaptive learning decisions."""


def decide(topic, score):
    score = float(score)

    if score < 50:
        return {
            "topic": topic,
            "difficulty": "beginner",
            "action": "reteach",
            "reason": (
                "The student needs additional explanation "
                f"and guided examples for {topic}."
            ),
        }

    if score < 80:
        return {
            "topic": topic,
            "difficulty": "intermediate",
            "action": "practice",
            "reason": (
                "The student understands some concepts "
                f"but needs more practice in {topic}."
            ),
        }

    return {
        "topic": topic,
        "difficulty": "advanced",
        "action": "advance",
        "reason": (
            "The student has demonstrated sufficient mastery. "
            f"Recommended action: advance for {topic}."
        ),
    }
