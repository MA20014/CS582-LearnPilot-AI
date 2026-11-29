
"""
LearnPilot AI 2.0
Adaptive Quiz Agent

Provides:
- Six Python learning modules
- Three difficulty levels
- 90 curated questions
- Concept-based question selection
- Personalized assessment feedback
- Persistent student memory integration
"""

import random
from copy import deepcopy

from curriculum import get_topics

from student_memory import (
    get_latest_attempt,
    get_weak_concepts,
    record_attempt,
    validate_student,
)


DIFFICULTIES = (
    "beginner",
    "intermediate",
    "advanced",
)


def question(text, options, correct, explanation, concept):

    return {
        "question": text,
        "options": options,
        "correct_answer": correct,
        "explanation": explanation,
        "concept": concept,
    }


QUESTION_BANK = {

    # ==========================================
    # MODULE 1: VARIABLES
    # ==========================================

    "Variables": {

        "beginner": [

            question(
                "Which operator assigns a value in Python?",
                ["=", "==", ">", "!="],
                "=",
                "The = operator assigns an object to a variable name.",
                "Variable assignment",
            ),

            question(
                "Which is a valid Python variable name?",
                [
                    "2student",
                    "student-name",
                    "student_name",
                    "class",
                ],
                "student_name",
                "Variable names may contain underscores but cannot begin with a digit or be reserved keywords.",
                "Variable naming",
            ),

        ],

        "intermediate": [

            question(
                "What is the value of x after x = 5; x += 3?",
                ["5", "3", "8", "15"],
                "8",
                "The += operator adds a value and assigns the result back to x.",
                "Updating variables",
            ),

            question(
                "What is the result of int('25')?",
                ["25 as an integer", "25 as a string", "Error", "2.5"],
                "25 as an integer",
                "int() converts a valid numeric string into an integer.",
                "Type conversion",
            ),

        ],

        "advanced": [

            question(
                "What is printed?\n"
                "a = [1, 2]\n"
                "b = a\n"
                "b.append(3)\n"
                "print(a)",
                ["[1, 2]", "[1, 2, 3]", "[3]", "Error"],
                "[1, 2, 3]",
                "Both variables reference the same mutable list.",
                "Object references",
            ),

            question(
                "Which keyword allows a function to reassign a module-level variable?",
                ["local", "global", "static", "public"],
                "global",
                "The global keyword directs assignment to the module-level namespace.",
                "Variable scope",
            ),

        ],

    },

    # ==========================================
    # MODULE 2: DATA TYPES
    # ==========================================

    "Data Types": {

        "beginner": [

            question(
                "What is the data type of 10?",
                ["int", "float", "str", "bool"],
                "int",
                "Whole-number literals have the int type.",
                "Integers",
            ),

            question(
                "What is the data type of True?",
                ["str", "float", "bool", "list"],
                "bool",
                "True and False are Boolean values.",
                "Booleans",
            ),

        ],

        "intermediate": [

            question(
                "What is the result of 5 / 2?",
                ["2", "2.5", "3", "Error"],
                "2.5",
                "The / operator performs true division.",
                "Numeric operations",
            ),

            question(
                "What is the result of bool('False')?",
                ["True", "False", "None", "Error"],
                "True",
                "Non-empty strings are truthy, regardless of their text.",
                "Type conversion",
            ),

        ],

        "advanced": [

            question(
                "Which of these objects is immutable?",
                ["list", "dict", "set", "tuple"],
                "tuple",
                "A tuple's element references cannot be reassigned after creation.",
                "Mutability",
            ),

            question(
                "What is the result of isinstance(True, int)?",
                ["True", "False", "None", "Error"],
                "True",
                "In Python, bool is a subclass of int.",
                "Type relationships",
            ),

        ],

    },

    # ==========================================
    # MODULE 3: CONDITIONALS
    # ==========================================

    "Conditionals": {

        "beginner": [

            question(
                "Which keyword begins a conditional statement?",
                ["if", "for", "def", "import"],
                "if",
                "The if keyword evaluates a condition.",
                "If statements",
            ),

            question(
                "Which operator checks equality?",
                ["=", "==", "!=", ">"],
                "==",
                "The == operator compares values for equality.",
                "Comparison operators",
            ),

        ],

        "intermediate": [

            question(
                "What is the result of True and False?",
                ["True", "False", "None", "Error"],
                "False",
                "Both operands must be truthy for this expression to be True.",
                "Logical operators",
            ),

            question(
                "Which keyword checks another condition after an if condition is false?",
                ["else", "elif", "while", "return"],
                "elif",
                "elif evaluates an additional condition when previous branches fail.",
                "Multiple conditions",
            ),

        ],

        "advanced": [

            question(
                "What is the result of False and (10 / 0)?",
                ["False", "True", "ZeroDivisionError", "None"],
                "False",
                "Short-circuit evaluation prevents the second operand from being evaluated.",
                "Short-circuit evaluation",
            ),

            question(
                "What is the result of 1 < 5 < 10?",
                ["True", "False", "10", "Error"],
                "True",
                "Python supports chained comparisons.",
                "Chained comparisons",
            ),

        ],

    },

    # ==========================================
    # MODULE 4: LOOPS
    # ==========================================

    "Loops": {

        "beginner": [

            question(
                "Which loop is commonly used to iterate over a sequence?",
                ["for", "if", "def", "class"],
                "for",
                "A for loop iterates over items in an iterable.",
                "For loops",
            ),

            question(
                "How many iterations does range(5) produce?",
                ["4", "5", "6", "Infinite"],
                "5",
                "range(5) produces the integers 0 through 4.",
                "Range function",
            ),

        ],

        "intermediate": [

            question(
                "Which keyword exits the nearest enclosing loop?",
                ["continue", "break", "pass", "yield"],
                "break",
                "break immediately exits the nearest enclosing loop.",
                "Loop control",
            ),

            question(
                "What is list(range(2, 8, 2))?",
                [
                    "[2, 4, 6]",
                    "[2, 4, 6, 8]",
                    "[0, 2, 4, 6]",
                    "[2, 8]",
                ],
                "[2, 4, 6]",
                "The stop value is excluded and the step is 2.",
                "Range function",
            ),

        ],

        "advanced": [

            question(
                "How many times does print execute?\n"
                "for i in range(3):\n"
                "    for j in range(4):\n"
                "        print(i, j)",
                ["7", "12", "4", "3"],
                "12",
                "The inner loop runs four times for each of three outer iterations.",
                "Nested loops",
            ),

            question(
                "When does a for loop's else block execute?",
                [
                    "When the loop finishes without break",
                    "Only after break",
                    "Before the loop",
                    "Never",
                ],
                "When the loop finishes without break",
                "A loop's else block executes on normal completion, including zero iterations.",
                "Loop else",
            ),

        ],

    },

    # ==========================================
    # MODULE 5: FUNCTIONS
    # ==========================================

    "Functions": {

        "beginner": [

            question(
                "Which keyword defines a function?",
                ["function", "def", "func", "method"],
                "def",
                "Python uses def to define a function.",
                "Function definition",
            ),

            question(
                "Which keyword sends a result back to the caller?",
                ["print", "return", "break", "continue"],
                "return",
                "return exits the function and provides a result.",
                "Return values",
            ),

        ],

        "intermediate": [

            question(
                "What is printed?\n"
                "def add(a, b=2):\n"
                "    return a + b\n"
                "print(add(3))",
                ["3", "5", "2", "Error"],
                "5",
                "The default argument supplies b = 2.",
                "Default parameters",
            ),

            question(
                "What does a function return if it has no return statement?",
                ["0", "False", "None", "Error"],
                "None",
                "Python implicitly returns None.",
                "Return values",
            ),

        ],

        "advanced": [

            question(
                "What is the result of (lambda x: x * 2)(5)?",
                ["5", "10", "25", "Error"],
                "10",
                "The lambda function multiplies its argument by two.",
                "Lambda functions",
            ),

            question(
                "What prevents a recursive function from calling itself indefinitely?",
                [
                    "A reachable base case",
                    "A print statement",
                    "A global variable",
                    "An import statement",
                ],
                "A reachable base case",
                "A base case terminates recursion when its condition is satisfied.",
                "Recursion",
            ),

        ],

    },

    # ==========================================
    # MODULE 6: LISTS AND DICTIONARIES
    # ==========================================

    "Lists and Dictionaries": {

        "beginner": [

            question(
                "Which expression creates a list?",
                [
                    "[1, 2, 3]",
                    "(1, 2, 3)",
                    "{1, 2, 3}",
                    "'1, 2, 3'",
                ],
                "[1, 2, 3]",
                "Square brackets are used for list literals.",
                "Creating lists",
            ),

            question(
                "What does a dictionary store?",
                [
                    "Key-value pairs",
                    "Only integers",
                    "Only strings",
                    "Only Boolean values",
                ],
                "Key-value pairs",
                "A dictionary maps unique keys to values.",
                "Dictionary keys and values",
            ),

        ],

        "intermediate": [

            question(
                "Which method adds one item to the end of a list?",
                ["append()", "pop()", "remove()", "clear()"],
                "append()",
                "append() adds a single object to the end of a list.",
                "List methods",
            ),

            question(
                "Which method retrieves a dictionary value with an optional default?",
                ["get()", "append()", "sort()", "reverse()"],
                "get()",
                "get() returns the value or a default when the key is missing.",
                "Dictionary methods",
            ),

        ],

        "advanced": [

            question(
                "What is the result of {x: x*x for x in range(3)}?",
                [
                    "{0: 0, 1: 1, 2: 4}",
                    "{1: 1, 2: 4, 3: 9}",
                    "[0, 1, 4]",
                    "Error",
                ],
                "{0: 0, 1: 1, 2: 4}",
                "A dictionary comprehension creates key-value pairs.",
                "Dictionary comprehensions",
            ),

            question(
                "What is printed?\n"
                "a = [[1], [2]]\n"
                "b = a.copy()\n"
                "b[0].append(3)\n"
                "print(a)",
                [
                    "[[1], [2]]",
                    "[[1, 3], [2]]",
                    "[[3], [2]]",
                    "Error",
                ],
                "[[1, 3], [2]]",
                "A shallow copy shares references to nested mutable objects.",
                "Copying mutable collections",
            ),

        ],

    },

}



# Stage 8: additional curated questions. Original questions are retained.
QUESTION_BANK['Variables']['beginner'].extend([
    question('What does print(x) display after x = 7?', ['7', 'x', 'None', '0'], '7', 'The name x refers to 7.', 'Printing variables'),
    question('Which name is case-sensitive and distinct from age?', ['Age', 'age', 'age with trailing spaces', ' age'], 'Age', 'Python distinguishes uppercase and lowercase letters.', 'Variable naming'),
    question('What does x = 2; x = 9 leave in x?', ['9', '2', '11', 'None'], '9', 'The second assignment rebinds x.', 'Variable assignment'),
])

QUESTION_BANK['Variables']['intermediate'].extend([
    question('What is x after x = 12; x //= 5?', ['2', '2.4', '5', '12'], '2', 'Floor division produces 2.', 'Updating variables'),
    question('What is str(42)?', ["'42'", '42', '4.2', 'None'], "'42'", 'str converts the integer to text.', 'Type conversion'),
    question('What is a after a, b = 1, 2; a, b = b, a?', ['2', '1', '3', 'None'], '2', 'Tuple unpacking swaps the bindings.', 'Variable assignment'),
])

QUESTION_BANK['Variables']['advanced'].extend([
    question('What is printed by a = [1]; b = a; b = [2]; print(a)?', ['[1]', '[2]', '[1, 2]', 'Error'], '[1]', 'Rebinding b does not mutate the original list.', 'Object references'),
    question('Which keyword rebinds a name in an enclosing function?', ['nonlocal', 'global', 'return', 'import'], 'nonlocal', 'nonlocal targets an enclosing function binding.', 'Variable scope'),
    question('What is printed by a = [1]; b = a[:]; b.append(2); print(a)?', ['[1]', '[1, 2]', '[2]', 'Error'], '[1]', 'Slicing creates a new outer list.', 'Object references'),
])

QUESTION_BANK['Data Types']['beginner'].extend([
    question('What is the type of 2.5?', ['float', 'int', 'str', 'bool'], 'float', 'A decimal literal is a float.', 'Floats'),
    question("What is the type of 'hello'?", ['str', 'int', 'float', 'bool'], 'str', 'Quoted text is a string.', 'Strings'),
    question('Which literal is a Boolean?', ['False', "'False'", '0', '[]'], 'False', 'False is a Boolean literal.', 'Booleans'),
])

QUESTION_BANK['Data Types']['intermediate'].extend([
    question('What is 7 // 2?', ['3', '3.5', '4', '2'], '3', 'Floor division rounds down.', 'Numeric operations'),
    question("What is len('Python')?", ['6', '5', '7', 'Error'], '6', 'The string contains six characters.', 'Strings'),
    question('What is bool([])?', ['False', 'True', 'None', 'Error'], 'False', 'An empty list is falsy.', 'Type conversion'),
])

QUESTION_BANK['Data Types']['advanced'].extend([
    question('What is the type of (1,)?', ['tuple', 'int', 'list', 'set'], 'tuple', 'The trailing comma creates a tuple.', 'Type relationships'),
    question('What is -7 // 2?', ['-4', '-3', '-3.5', '4'], '-4', 'Floor division rounds toward negative infinity.', 'Numeric operations'),
    question('Which expression raises TypeError?', ['hash([1])', 'hash((1,))', 'hash(1)', "hash('a')"], 'hash([1])', 'Lists are unhashable.', 'Mutability'),
])

QUESTION_BANK['Conditionals']['beginner'].extend([
    question('Which keyword provides a fallback branch?', ['else', 'elif', 'for', 'def'], 'else', 'else runs when prior conditions are false.', 'Else statements'),
    question('What is 4 > 2?', ['True', 'False', '4', 'None'], 'True', 'Four is greater than two.', 'Comparison operators'),
    question('What does != mean?', ['Not equal', 'Equal', 'Assignment', 'Greater than'], 'Not equal', '!= tests inequality.', 'Comparison operators'),
])

QUESTION_BANK['Conditionals']['intermediate'].extend([
    question('What is not (3 == 3)?', ['False', 'True', '3', 'None'], 'False', 'not reverses the Boolean result.', 'Logical operators'),
    question('What is True or False?', ['True', 'False', 'None', 'Error'], 'True', 'At least one operand is true.', 'Logical operators'),
    question("What is 'yes' if 5 > 2 else 'no'?", ["'yes'", "'no'", 'True', 'Error'], "'yes'", 'The true branch is selected.', 'Multiple conditions'),
])

QUESTION_BANK['Conditionals']['advanced'].extend([
    question('What is 0 or 8?', ['8', '0', 'True', 'False'], '8', 'or returns the second operand when the first is falsy.', 'Short-circuit evaluation'),
    question('What is 3 < 2 < 1?', ['False', 'True', '1', 'Error'], 'False', 'The first comparison is false.', 'Chained comparisons'),
    question('What is True or (1 / 0)?', ['True', 'False', 'ZeroDivisionError', 'None'], 'True', 'The second operand is not evaluated.', 'Short-circuit evaluation'),
])

QUESTION_BANK['Loops']['beginner'].extend([
    question('Which loop repeats while a condition is true?', ['while', 'if', 'def', 'return'], 'while', 'while checks a condition before each iteration.', 'While loops'),
    question('What is list(range(3))?', ['[0, 1, 2]', '[1, 2, 3]', '[0, 1, 2, 3]', '[3]'], '[0, 1, 2]', 'The stop value is excluded.', 'Range function'),
    question('Which statement skips to the next iteration?', ['continue', 'break', 'return', 'def'], 'continue', 'continue skips the rest of the current iteration.', 'Continue statement'),
])

QUESTION_BANK['Loops']['intermediate'].extend([
    question('What is sum(range(4))?', ['6', '10', '4', '3'], '6', 'The sum is 0 + 1 + 2 + 3.', 'For loops'),
    question('What is list(range(5, 0, -2))?', ['[5, 3, 1]', '[5, 3, 1, 0]', '[1, 3, 5]', '[]'], '[5, 3, 1]', 'The negative step counts down, excluding zero.', 'Range function'),
    question('Which statement immediately terminates a while loop?', ['break', 'continue', 'pass', 'elif'], 'break', 'break exits the nearest loop.', 'Break statement'),
])

QUESTION_BANK['Loops']['advanced'].extend([
    question('What is [x*x for x in range(4) if x % 2 == 0]?', ['[0, 4]', '[0, 1, 4, 9]', '[2, 4]', '[1, 9]'], '[0, 4]', 'Only even inputs are squared.', 'List comprehensions'),
    question("What is list(enumerate(['a', 'b'], start=1))?", ["[(1, 'a'), (2, 'b')]", "[(0, 'a'), (1, 'b')]", "['a', 'b']", '[1, 2]'], "[(1, 'a'), (2, 'b')]", 'enumerate pairs each item with a counter starting at one.', 'Enumerate and zip'),
    question("What is list(zip([1, 2], ['a']))?", ["[(1, 'a')]", "[(1, 'a'), (2, None)]", "[1, 2, 'a']", 'Error'], "[(1, 'a')]", 'zip stops at the shortest iterable by default.', 'Enumerate and zip'),
])

QUESTION_BANK['Functions']['beginner'].extend([
    question('How do you call a function named greet?', ['greet()', 'def greet', 'call greet', 'greet[]'], 'greet()', 'Parentheses invoke a callable.', 'Calling functions'),
    question('In def f(x): return x, what is x?', ['A parameter', 'A module', 'A keyword', 'A loop'], 'A parameter', 'x names an input to the function.', 'Parameters'),
    question("What does len('abc') return?", ['3', '2', '4', "'abc'"], '3', 'len returns the number of characters.', 'Calling functions'),
])

QUESTION_BANK['Functions']['intermediate'].extend([
    question('What does def f(x): return x * 3 produce for f(4)?', ['12', '7', '4', 'None'], '12', 'The argument is multiplied by three.', 'Return values'),
    question('In def f(a, b=5): return a+b, what is f(2, b=3)?', ['5', '7', '3', 'Error'], '5', 'The explicit keyword argument overrides the default.', 'Default parameters'),
    question('What type is args inside def f(*args)?', ['tuple', 'list', 'dict', 'str'], 'tuple', 'Extra positional arguments are collected into a tuple.', 'Parameters'),
])

QUESTION_BANK['Functions']['advanced'].extend([
    question('What is (lambda x, y: x+y)(2, 4)?', ['6', '8', '2', 'Error'], '6', 'The lambda returns the sum.', 'Lambda functions'),
    question('When are default argument expressions evaluated?', ['When the function is defined', 'At every call', 'Only on return', 'Never'], 'When the function is defined', 'Defaults are evaluated at definition time.', 'Default parameters'),
    question('What does a closure retain access to?', ['Bindings in its enclosing scope', 'Only global variables', 'Only its return value', 'No variables'], 'Bindings in its enclosing scope', 'A closure can access captured enclosing bindings.', 'Variable scope'),
])

QUESTION_BANK['Lists and Dictionaries']['beginner'].extend([
    question('What is [10, 20, 30][1]?', ['20', '10', '30', 'Error'], '20', 'Indexing starts at zero.', 'Accessing list elements'),
    question("What is {'name': 'Ada'}['name']?", ["'Ada'", "'name'", 'None', 'Error'], "'Ada'", 'The key retrieves its associated value.', 'Dictionary keys and values'),
    question('Which expression creates an empty dictionary?', ['{}', '[]', '()', 'set()'], '{}', 'Empty braces create a dictionary.', 'Dictionary keys and values'),
])

QUESTION_BANK['Lists and Dictionaries']['intermediate'].extend([
    question('What is [1, 2, 3][-1]?', ['3', '1', '2', 'Error'], '3', 'Negative one selects the last item.', 'Accessing list elements'),
    question("What is {'a': 1}.get('b', 0)?", ['0', '1', 'None', 'KeyError'], '0', 'get returns the supplied default for a missing key.', 'Dictionary methods'),
    question('What does [1, 2, 3].pop() return?', ['3', '1', '[1, 2]', 'None'], '3', 'pop removes and returns the last item by default.', 'List methods'),
])

QUESTION_BANK['Lists and Dictionaries']['advanced'].extend([
    question("What is {k: v for k, v in [('a', 1), ('a', 2)]}?", ["{'a': 2}", "{'a': 1}", "{'a': [1, 2]}", 'Error'], "{'a': 2}", 'The later value replaces the earlier value for the same key.', 'Dictionary comprehensions'),
    question('Which function makes a recursive copy of nested lists?', ['copy.deepcopy', 'list.copy', 'list', 'tuple'], 'copy.deepcopy', 'deepcopy recursively copies nested objects.', 'Copying mutable collections'),
    question('What is [x for x in range(5) if x % 2]?', ['[1, 3]', '[0, 2, 4]', '[0, 1, 2, 3, 4]', '[]'], '[1, 3]', 'Odd numbers have a truthy remainder.', 'List comprehensions'),
])


def validate_quiz_topic(topic):

    if topic not in get_topics():
        raise ValueError(f"Unknown curriculum topic: {topic}")

    if topic not in QUESTION_BANK:
        raise ValueError(f"No question bank for: {topic}")

    return topic


def validate_difficulty(difficulty):

    if not isinstance(difficulty, str):
        raise ValueError("Difficulty must be a string.")

    difficulty = difficulty.strip().lower()

    if difficulty not in DIFFICULTIES:
        raise ValueError(
            "Difficulty must be beginner, intermediate or advanced."
        )

    return difficulty


def get_available_questions(topic, difficulty):
    """Return an independent copy of the selected question pool."""

    topic = validate_quiz_topic(topic)
    difficulty = validate_difficulty(difficulty)

    return deepcopy(
        QUESTION_BANK[topic][difficulty]
    )


def get_question_count():
    """Count all questions in the adaptive bank."""

    return sum(
        len(questions)
        for levels in QUESTION_BANK.values()
        for questions in levels.values()
    )


def generate_adaptive_quiz(
    student_id,
    topic,
    num_questions=2,
    difficulty=None,
    db_path=None,
    seed=None,
):
    """
    Select questions using the student's latest difficulty
    and previous concept-level mistakes.
    """

    student_id = validate_student(student_id)
    topic = validate_quiz_topic(topic)

    if (
        not isinstance(num_questions, int)
        or isinstance(num_questions, bool)
        or num_questions < 1
    ):
        raise ValueError(
            "Number of questions must be a positive integer."
        )

    latest = get_latest_attempt(
        student_id,
        topic,
        db_path=db_path,
    )

    if difficulty is None:

        difficulty = (
            latest["difficulty"]
            if latest
            else "beginner"
        )

    difficulty = validate_difficulty(difficulty)

    questions = get_available_questions(
        topic,
        difficulty,
    )

    if num_questions > len(questions):

        raise ValueError(
            f"Only {len(questions)} questions are available "
            f"for {topic} at {difficulty} level."
        )

    weak_concepts = get_weak_concepts(
        student_id,
        topic,
        db_path=db_path,
    )

    priorities = {
        item["concept"]: item["error_rate"]
        for item in weak_concepts
    }

    rng = random.Random(seed)

    # Randomize before sorting so equal-priority
    # questions can appear in different orders.

    rng.shuffle(questions)

    questions.sort(
        key=lambda item: priorities.get(
            item["concept"], 0
        ),
        reverse=True,
    )

    selected = questions[:num_questions]

    for item in selected:

        rng.shuffle(item["options"])

        item["difficulty"] = difficulty
        item["topic"] = topic

    return {
        "student_id": student_id,
        "topic": topic,
        "difficulty": difficulty,
        "questions": selected,
        "question_count": len(selected),
        "weak_concepts": weak_concepts,
    }


def evaluate_quiz(quiz, submitted_answers):
    """Grade a completed quiz without using an LLM."""

    questions = quiz["questions"]

    if not questions:
        raise ValueError("The quiz cannot be empty.")

    if len(submitted_answers) != len(questions):

        raise ValueError(
            "Every question must have a submitted answer."
        )

    review = []
    correct_count = 0

    for item, selected in zip(
        questions,
        submitted_answers,
    ):

        if selected not in item["options"]:

            raise ValueError(
                "Submitted answer is not a valid option."
            )

        correct = (
            selected == item["correct_answer"]
        )

        if correct:
            correct_count += 1

        review.append({
            "question": item["question"],
            "student_answer": selected,
            "correct_answer": item["correct_answer"],
            "explanation": item["explanation"],
            "concept": item["concept"],
            "is_correct": correct,
        })

    total = len(questions)

    score = correct_count / total * 100

    return {
        "score": score,
        "correct_count": correct_count,
        "incorrect_count": total - correct_count,
        "total_questions": total,
        "answers": review,
        "mistakes": [
            item for item in review
            if not item["is_correct"]
        ],
    }


def submit_adaptive_quiz(
    quiz,
    submitted_answers,
    kind="assessment",
    db_path=None,
):
    """
    Evaluate the quiz and save the result using
    persistent student memory and LangGraph.
    """

    result = evaluate_quiz(
        quiz,
        submitted_answers,
    )

    decision = record_attempt(
        student_id=quiz["student_id"],
        topic=quiz["topic"],
        score=result["score"],
        answers=result["answers"],
        kind=kind,
        db_path=db_path,
    )

    return {
        **result,
        "student_id": quiz["student_id"],
        "topic": quiz["topic"],
        "quiz_difficulty": quiz["difficulty"],
        "next_difficulty": decision["difficulty"],
        "recommended_action": decision["action"],
        "reason": decision["reason"],
        "recommendation": decision["recommendation"],
        "attempt_id": decision["attempt_id"],
    }


def build_quiz_feedback(result):
    """Create readable, concept-specific assessment feedback."""

    score = result["score"]

    lines = [
        "### Personalized Assessment Feedback",
        "",
        f"Score: {score:.1f}%",
        f"Correct answers: "
        f"{result['correct_count']}/"
        f"{result['total_questions']}",
        "",
    ]

    if not result["mistakes"]:

        lines.append(
            "Excellent work! All submitted answers were correct."
        )

    else:

        lines.append(
            "Focus on the following concepts:"
        )

        for mistake in result["mistakes"]:

            lines.extend([
                "",
                f"**{mistake['concept']}**",
                f"- Question: {mistake['question']}",
                f"- Your answer: {mistake['student_answer']}",
                f"- Correct answer: {mistake['correct_answer']}",
                f"- Explanation: {mistake['explanation']}",
            ])

    if "recommended_action" in result:

        lines.extend([
            "",
            "### Recommended Next Step",
            "",
            f"Action: {result['recommended_action'].title()}",
            f"Difficulty: {result['next_difficulty'].title()}",
        ])

    return "\n".join(lines)


if __name__ == "__main__":

    print("=" * 55)
    print("LearnPilot AI 2.0 Adaptive Quiz Agent")
    print("=" * 55)

    print("Total modules:", len(QUESTION_BANK))
    print("Difficulty levels:", len(DIFFICULTIES))
    print("Total questions:", get_question_count())

    for topic, levels in QUESTION_BANK.items():

        print(f"\n{topic}")

        for level, questions in levels.items():

            print(
                f"  {level.title()}: "
                f"{len(questions)} questions"
            )

    print("\nAdaptive question bank loaded successfully.")
