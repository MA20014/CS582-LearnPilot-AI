
"""Verified educational content for LearnPilot AI 2.0."""

from curriculum import get_topics


# ============================================================
# CURRICULUM SYNCHRONIZATION
# ============================================================

TOPICS = list(get_topics())


# ============================================================
# EDUCATIONAL LESSONS
# ============================================================

LESSONS = {
    "Variables": (
        "Variables store references to values using assignment (=). "
        "Example: age = 20. Python variables can refer to numbers, "
        "strings, lists, and other objects."
    ),

    "Data Types": (
        "Common Python types include int, float, str, bool, "
        "list, tuple, and dict. Example: age = 20 is an int, "
        "while name = 'Alice' is a str."
    ),

    "Conditionals": (
        "Conditional statements use if, elif, and else to "
        "select actions based on conditions. "
        "Example: if score >= 80: print('Pass')."
    ),

    "Loops": (
        "A for loop iterates through a sequence or iterable. "
        "A while loop repeats while a condition is true. "
        "Example: for i in range(3): print(i)."
    ),

    "Functions": (
        "Functions group reusable code and are defined with def. "
        "Parameters accept inputs and return sends a result back. "
        "Example: def add(a, b): return a + b."
    ),

    "Lists and Dictionaries": (
        "Lists are ordered, mutable collections of items. "
        "List elements can be accessed using zero-based indexes. "
        "Lists support operations such as append, remove, and pop. "
        "Example: numbers = [10, 20, 30]. "
        "The expression numbers[1] returns 20. "
        "Dictionaries store information as key-value pairs. "
        "Dictionary values can be accessed using their keys. "
        "Example: student = {'name': 'Alice', 'score': 90}. "
        "The expression student['score'] returns 90. "
        "Lists and dictionaries are useful for organizing, "
        "storing, retrieving, and updating information."
    ),
}


# ============================================================
# VERIFIED ASSESSMENT QUESTIONS
# ============================================================

QUESTIONS = {

    # --------------------------------------------------------
    # MODULE 1: VARIABLES
    # --------------------------------------------------------

    "Variables": [
        {
            "question": "Which operator assigns a value?",
            "options": ["=", "==", "!=", ">"],
            "answer": "=",
            "explanation": "= assigns a value to a variable.",
        },
        {
            "question": "Which is a valid variable assignment?",
            "options": [
                "2name = 'A'",
                "name = 'A'",
                "name == 'A'",
                "def = 2",
            ],
            "answer": "name = 'A'",
            "explanation": (
                "Variable names cannot start with digits "
                "or be keywords."
            ),
        },
        {
            "question": "What is the value of x after x = 10?",
            "options": ["'x'", "10", "None", "True"],
            "answer": "10",
            "explanation": "x refers to the integer value 10.",
        },
    ],

    # --------------------------------------------------------
    # MODULE 2: DATA TYPES
    # --------------------------------------------------------

    "Data Types": [
        {
            "question": "What is the type of 3.14?",
            "options": ["int", "float", "str", "bool"],
            "answer": "float",
            "explanation": "3.14 is a floating-point number.",
        },
        {
            "question": "Which value is a string?",
            "options": ["25", "'hello'", "False", "2.5"],
            "answer": "'hello'",
            "explanation": "Strings contain text enclosed in quotes.",
        },
        {
            "question": "Which type stores True or False?",
            "options": ["int", "str", "bool", "list"],
            "answer": "bool",
            "explanation": "Boolean values are True and False.",
        },
    ],

    # --------------------------------------------------------
    # MODULE 3: CONDITIONALS
    # --------------------------------------------------------

    "Conditionals": [
        {
            "question": "Which keyword begins a conditional?",
            "options": ["for", "if", "def", "return"],
            "answer": "if",
            "explanation": "if evaluates a condition.",
        },
        {
            "question": "Which keyword checks another condition?",
            "options": ["elif", "while", "break", "pass"],
            "answer": "elif",
            "explanation": "elif checks an additional condition.",
        },
        {
            "question": "What does else represent?",
            "options": [
                "A loop",
                "A function",
                "A fallback branch",
                "An import",
            ],
            "answer": "A fallback branch",
            "explanation": (
                "else executes when previous conditions are false."
            ),
        },
    ],

    # --------------------------------------------------------
    # MODULE 4: LOOPS
    # --------------------------------------------------------

    "Loops": [
        {
            "question": "Which loop iterates over a sequence?",
            "options": ["for", "if", "def", "return"],
            "answer": "for",
            "explanation": "for iterates through items in an iterable.",
        },
        {
            "question": "What does range(3) generate?",
            "options": ["1,2,3", "0,1,2", "0,1,2,3", "3"],
            "answer": "0,1,2",
            "explanation": "range(3) generates 0, 1, and 2.",
        },
        {
            "question": "Which statement exits a loop?",
            "options": ["continue", "break", "pass", "elif"],
            "answer": "break",
            "explanation": "break exits the nearest enclosing loop.",
        },
    ],

    # --------------------------------------------------------
    # MODULE 5: FUNCTIONS
    # --------------------------------------------------------

    "Functions": [
        {
            "question": "Which keyword defines a function?",
            "options": ["function", "def", "class", "import"],
            "answer": "def",
            "explanation": "def defines a Python function.",
        },
        {
            "question": "Which keyword sends a result back?",
            "options": ["print", "yield", "return", "input"],
            "answer": "return",
            "explanation": "return sends a value to the caller.",
        },
        {
            "question": "What is a function parameter?",
            "options": [
                "An input name",
                "A loop",
                "An error",
                "A module",
            ],
            "answer": "An input name",
            "explanation": (
                "Parameters name inputs accepted by a function."
            ),
        },
    ],

    # --------------------------------------------------------
    # MODULE 6: LISTS AND DICTIONARIES
    # --------------------------------------------------------

    "Lists and Dictionaries": [
        {
            "question": "Which expression creates a Python list?",
            "options": [
                "[1, 2, 3]",
                "{'a': 1}",
                "(1, 2, 3)",
                "'1, 2, 3'",
            ],
            "answer": "[1, 2, 3]",
            "explanation": (
                "Lists are created using square brackets. "
                "They can contain multiple values and are mutable."
            ),
        },
        {
            "question": "What is the output of [10, 20, 30][1]?",
            "options": ["10", "20", "30", "1"],
            "answer": "20",
            "explanation": (
                "Python lists use zero-based indexing. "
                "Index 0 refers to the first element, "
                "and index 1 refers to the second element."
            ),
        },
        {
            "question": (
                "How do you access the value associated "
                "with the key 'name' in a dictionary d?"
            ),
            "options": [
                "d['name']",
                "d(0)",
                "d.name",
                "d[1]",
            ],
            "answer": "d['name']",
            "explanation": (
                "Dictionary values are accessed using their "
                "corresponding keys inside square brackets."
            ),
        },
    ],
}