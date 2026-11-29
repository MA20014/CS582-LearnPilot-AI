from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'knowledge_base'
LESSONS = {
'01_python_variables.txt': '''PYTHON VARIABLES
Beginner: A variable is a name bound to a value. Example: age = 20; print(age) displays 20. Names are case-sensitive. Use letters, underscores and digits, but never start with a digit or use a reserved keyword. Spaces inside identifiers are invalid.
Intermediate: Reassignment changes the value associated with a name. Example: x = 10; x = 5; print(x) displays 5. Python names can refer to objects of different types over time.
Advanced: Assignment binds names to objects; it does not necessarily copy objects. Two names can refer to the same mutable list. Use descriptive names and avoid shadowing built-ins.
Common mistakes: 1age is invalid; class is reserved; age and Age are distinct. Whitespace around an identifier is not part of its name. print(x) displays the current value of x when it is defined.
Practice: Is student_name valid? Why is 2ndPlace invalid? What does print(x) display after x = 7? Answers: yes; starts with a digit; 7.
''',
'02_python_data_types.txt': '''PYTHON DATA TYPES
Beginner: int represents integers, float represents floating-point numbers, str represents text, and bool represents True or False. Examples: 7, 3.5, "hello", True. Use type(value) to inspect a type.
Intermediate: int("42") returns 42; str(42) returns "42". input() returns a string. The expression "2" + "3" produces "23", whereas 2 + 3 produces 5.
Advanced: Floating-point arithmetic can have rounding error. None represents absence of a value. Empty strings and collections are false in Boolean contexts. Use isinstance for type checks.
Common mistakes: int("hello") raises ValueError; adding a string to an integer raises TypeError. bool("False") is True because the string is nonempty.
Practice: What is type(3.5)? What is int("12") + 3? What is bool("")? Answers: float; 15; False.
''',
'03_python_conditionals.txt': '''PYTHON CONDITIONALS
Beginner: if executes a block when a condition is true. elif checks another condition; else handles remaining cases. Example:\nif age >= 18:\n    print("Adult")\nelse:\n    print("Minor")
Intermediate: Use == for equality, != for inequality, and, or, not for Boolean logic. An if/elif chain executes only the first matching branch.
Advanced: Boolean operators short-circuit. In a and b, b is evaluated only if a is truthy. Use parentheses to clarify compound conditions and avoid unnecessary nesting.
Common mistakes: Using = instead of == in comparisons; incorrect indentation; ordering broad conditions before narrower ones.
Practice: What prints for age = 20 in the example? Is 5 > 3 and 2 > 4 true? Answers: Adult; False.
''',
'04_python_loops.txt': '''PYTHON LOOPS
Beginner: A for loop iterates over an iterable. Example:\nfor i in range(3):\n    print(i)\nThis prints 0, 1, 2. A while loop repeats while its condition is true.
Intermediate: break exits the nearest loop; continue skips the rest of the current iteration. range(start, stop, step) excludes stop. enumerate provides index and value.
Advanced: Nested loops multiply iteration counts when their ranges are independent. Prefer direct iteration when indexes are unnecessary. A loop else block runs if the loop finishes without break.
Common mistakes: Off-by-one errors, forgetting to update a while-loop counter, and modifying a collection while iterating over it.
Practice: List range(1, 4). What does break do? Answers: 1, 2, 3; exits the nearest loop.
''',
'05_python_functions.txt': '''PYTHON FUNCTIONS
Beginner: Functions group reusable behavior. Example:\ndef add(a, b):\n    return a + b\nprint(add(2, 3))\nThis prints 5. Parameters appear in the definition; arguments are supplied in a call.
Intermediate: return sends a result to the caller and ends the function. A function without an explicit return value returns None. Local names generally belong to the function scope.
Advanced: Default arguments are evaluated when a function is defined. Avoid mutable defaults; use None and create a new list inside the function. Functions can be passed as values.
Common mistakes: Confusing print with return, missing arguments, and using a local variable outside its scope.
Practice: What does add(4, 6) return? What does a function without return return? Answers: 10; None.
''',
'06_python_lists_dictionaries.txt': '''PYTHON LISTS AND DICTIONARIES
Beginner: Lists store ordered items. Example: colors = ["red", "blue"]; colors[0] is "red". Dictionaries map keys to values. Example: student = {"name": "Alice", "score": 80}; student["score"] is 80.
Intermediate: append adds a list item; len returns the number of items. List slicing excludes the stop index. Dictionary get can supply a default for a missing key. items() iterates over key-value pairs.
Advanced: Lists and dictionaries are mutable. Assignment can create aliases rather than copies. A shallow copy does not recursively copy nested objects. Dictionary keys must be hashable.
Common mistakes: Accessing an invalid list index raises IndexError; indexing a missing dictionary key raises KeyError; confusing indexes with dictionary keys.
Practice: What is [10, 20, 30][1]? What is {"a": 1}.get("b", 0)? Answers: 20; 0.
'''
}

def main():
    ROOT.mkdir(exist_ok=True)
    for name, content in LESSONS.items():
        path = ROOT / name
        if path.exists():
            print(f'SKIPPED (already exists): {name}')
            continue
        with path.open('x', encoding='utf-8') as f:
            f.write(content)
        print(f'CREATED: {name}')
    print(f'\nEducational files present: {sum((ROOT / n).is_file() for n in LESSONS)}/{len(LESSONS)}')
    print('Folder:', ROOT)
    print('No database records were changed. Indexing is a separate step.')

if __name__ == '__main__':
    main()
