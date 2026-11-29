
"""
LearnPilot AI 2.0
Synchronized Legacy Quiz Bank

Provides:
- Six Python curriculum modules
- Three difficulty levels
- 90 curated questions
- Legacy question format compatibility
- Independent question copies
- Deterministic score calculation
"""

from copy import deepcopy

from curriculum import get_topics

from adaptive_quiz import (
    QUESTION_BANK,
    DIFFICULTIES,
)


# ============================================================
# 1. BUILD SYNCHRONIZED QUESTION BANK
# ============================================================

def build_legacy_question_bank():
    """
    Convert adaptive questions into the legacy format.

    The adaptive question bank remains the primary
    source of educational questions.
    """

    bank = {}

    for topic in get_topics():

        bank[topic] = []

        for difficulty in DIFFICULTIES:

            questions = QUESTION_BANK[topic][difficulty]

            for item in questions:

                bank[topic].append({
                    "question": item["question"],
                    "options": deepcopy(item["options"]),
                    "answer": item["correct_answer"],
                    "explanation": item["explanation"],
                    "concept": item["concept"],
                    "difficulty": difficulty,
                })

    return bank


QUIZ_BANK = build_legacy_question_bank()


# ============================================================
# 2. RETRIEVE QUESTIONS
# ============================================================

def get_questions(topic, difficulty=None):
    """
    Return an independent copy of questions.

    If difficulty is omitted, return questions
    from all three difficulty levels.
    """

    questions = QUIZ_BANK.get(topic, [])

    if difficulty is not None:

        if not isinstance(difficulty, str):
            raise ValueError(
                "Difficulty must be a string."
            )

        difficulty = difficulty.strip().lower()

        if difficulty not in DIFFICULTIES:
            raise ValueError(
                "Difficulty must be beginner, "
                "intermediate or advanced."
            )

        questions = [
            item
            for item in questions
            if item["difficulty"] == difficulty
        ]

    return deepcopy(questions)


# ============================================================
# 3. CALCULATE QUIZ SCORE
# ============================================================

def calculate_score(questions, answers):
    """
    Calculate a percentage score using the
    original legacy scoring interface.
    """

    if not questions:
        return 0.0

    correct = sum(
        1
        for index, question in enumerate(questions)
        if answers.get(index) == question["answer"]
    )

    return round(
        100 * correct / len(questions),
        2,
    )


# ============================================================
# 4. QUESTION BANK STATISTICS
# ============================================================

def get_question_count():

    return sum(
        len(questions)
        for questions in QUIZ_BANK.values()
    )


def get_quiz_bank_statistics():

    return {
        "total_modules": len(QUIZ_BANK),
        "total_questions": get_question_count(),
        "difficulty_levels": list(DIFFICULTIES),
        "modules": {
            topic: {
                "total": len(questions),
                **{
                    level: sum(
                        item["difficulty"] == level
                        for item in questions
                    )
                    for level in DIFFICULTIES
                },
            }
            for topic, questions in QUIZ_BANK.items()
        },
    }


# ============================================================
# 5. COMMAND LINE VERIFICATION
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("LEARNPILOT AI - SYNCHRONIZED QUIZ BANK")
    print("=" * 60)

    stats = get_quiz_bank_statistics()

    print("Total modules:", stats["total_modules"])
    print("Total questions:", stats["total_questions"])
    print("Difficulty levels:", len(DIFFICULTIES))

    for topic, details in stats["modules"].items():

        print(f"\n{topic}")
        print(f"  Total: {details['total']} questions")

        for level in DIFFICULTIES:

            print(
                f"  {level.title()}: "
                f"{details[level]} questions"
            )

    print("\nQuiz bank synchronization successful.")
    print("=" * 60)
