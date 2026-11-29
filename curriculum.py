
"""Structured Python curriculum for LearnPilot AI 2.0."""

SUBJECT = "Python Programming Fundamentals"

DIFFICULTIES = (
    "beginner",
    "intermediate",
    "advanced",
)

CURRICULUM = {
    "Variables": {
        "id": 1,
        "description": "Learn how Python names reference values.",
        "prerequisites": [],
        "levels": {
            "beginner": [
                "Variable assignment",
                "Variable naming rules",
                "Printing variables",
            ],
            "intermediate": [
                "Multiple assignment",
                "Type conversion",
                "Updating variables",
            ],
            "advanced": [
                "Object references",
                "Mutability",
                "Variable scope",
            ],
        },
        "example": 'name = "Student"\nprint(name)',
    },

    "Data Types": {
        "id": 2,
        "description": "Understand Python's fundamental data types.",
        "prerequisites": ["Variables"],
        "levels": {
            "beginner": [
                "Integers",
                "Floats",
                "Strings",
                "Booleans",
            ],
            "intermediate": [
                "Type conversion",
                "String operations",
                "Arithmetic operations",
            ],
            "advanced": [
                "Type checking",
                "Mutable and immutable objects",
                "Type annotations",
            ],
        },
        "example": (
            'age = 25\n'
            'price = 19.99\n'
            'name = "Student"\n'
            'active = True'
        ),
    },

    "Conditionals": {
        "id": 3,
        "description": "Make decisions using conditional statements.",
        "prerequisites": ["Variables", "Data Types"],
        "levels": {
            "beginner": [
                "If statements",
                "Else statements",
                "Comparison operators",
            ],
            "intermediate": [
                "Elif statements",
                "Logical operators",
                "Nested conditions",
            ],
            "advanced": [
                "Conditional expressions",
                "Short-circuit evaluation",
                "Complex decision logic",
            ],
        },
        "example": (
            "score = 85\n"
            "if score >= 80:\n"
            '    print("Excellent")\n'
            "else:\n"
            '    print("Keep practicing")'
        ),
    },

    "Loops": {
        "id": 4,
        "description": "Automate repetitive tasks using iteration.",
        "prerequisites": [
            "Variables",
            "Data Types",
            "Conditionals",
        ],
        "levels": {
            "beginner": [
                "For loops",
                "While loops",
                "Range function",
            ],
            "intermediate": [
                "Break and continue",
                "Nested loops",
                "Iterating over collections",
            ],
            "advanced": [
                "List comprehensions",
                "Enumerate and zip",
                "Iteration efficiency",
            ],
        },
        "example": (
            "for number in range(5):\n"
            "    print(number)"
        ),
    },

    "Functions": {
        "id": 5,
        "description": "Create reusable blocks of Python code.",
        "prerequisites": [
            "Variables",
            "Conditionals",
            "Loops",
        ],
        "levels": {
            "beginner": [
                "Defining functions",
                "Calling functions",
                "Return values",
            ],
            "intermediate": [
                "Parameters and arguments",
                "Default parameters",
                "Local and global scope",
            ],
            "advanced": [
                "Lambda functions",
                "Recursion",
                "Higher-order functions",
            ],
        },
        "example": (
            "def add(a, b):\n"
            "    return a + b\n\n"
            "print(add(3, 5))"
        ),
    },

    "Lists and Dictionaries": {
        "id": 6,
        "description": "Store and organize collections of data.",
        "prerequisites": [
            "Variables",
            "Data Types",
            "Loops",
            "Functions",
        ],
        "levels": {
            "beginner": [
                "Creating lists",
                "Accessing list elements",
                "Dictionary keys and values",
            ],
            "intermediate": [
                "List methods",
                "Dictionary methods",
                "Iterating through collections",
            ],
            "advanced": [
                "Nested collections",
                "Dictionary comprehensions",
                "Copying mutable collections",
            ],
        },
        "example": (
            'students = ["Alex", "Sam"]\n'
            'scores = {"Alex": 90, "Sam": 85}\n'
            'print(scores["Alex"])'
        ),
    },
}


TOPICS = list(CURRICULUM.keys())


def get_topics():
    """Return all available curriculum topics."""
    return list(CURRICULUM.keys())


def get_module(topic):
    """Return the curriculum information for a topic."""
    if topic not in CURRICULUM:
        raise ValueError(f"Unknown curriculum topic: {topic}")

    return CURRICULUM[topic]


def get_learning_objectives(topic, difficulty="beginner"):
    """Return objectives for a specific learning level."""
    difficulty = difficulty.strip().lower()

    if difficulty not in DIFFICULTIES:
        raise ValueError(
            f"Unsupported difficulty: {difficulty}"
        )

    module = get_module(topic)

    return list(module["levels"][difficulty])


def get_prerequisites(topic):
    """Return the prerequisite modules."""
    return list(get_module(topic)["prerequisites"])


def get_next_topic(topic):
    """Return the next curriculum topic, if available."""
    get_module(topic)

    index = TOPICS.index(topic)

    if index + 1 < len(TOPICS):
        return TOPICS[index + 1]

    return None


def get_example(topic):
    """Return a basic verified code example."""
    return get_module(topic)["example"]


def get_curriculum_context(topic, difficulty):
    """Build structured curriculum context for AI agents."""
    module = get_module(topic)

    objectives = get_learning_objectives(
        topic,
        difficulty,
    )

    objective_text = "\n".join(
        f"- {objective}"
        for objective in objectives
    )

    return (
        f"Subject: {SUBJECT}\n"
        f"Module: {topic}\n"
        f"Difficulty: {difficulty.lower()}\n"
        f"Description: {module['description']}\n"
        f"Learning objectives:\n{objective_text}\n\n"
        f"Example:\n{module['example']}"
    )


if __name__ == "__main__":
    print("=" * 60)
    print(SUBJECT)
    print("=" * 60)

    for topic in get_topics():
        module = get_module(topic)

        print(f"\nModule {module['id']}: {topic}")

        for level in DIFFICULTIES:
            print(f"\n{level.title()}:")

            for objective in get_learning_objectives(
                topic,
                level,
            ):
                print(f"  - {objective}")

    print("\nCurriculum loaded successfully.")
