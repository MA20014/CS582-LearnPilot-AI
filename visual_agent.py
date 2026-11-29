
"""
LearnPilot AI 2.0 - Adaptive Visual Learning Agent.

Generates curriculum-based diagrams, concept maps,
execution flowcharts and personalized revision guidance.
"""

from datetime import datetime, timezone

from graphviz import Digraph

from curriculum import get_topics
from notes_agent import build_notes_profile


# ============================================================
# 1. CONFIGURATION
# ============================================================

VALID_LEVELS = (
    "beginner",
    "intermediate",
    "advanced",
)

DIAGRAM_TYPES = (
    "flowchart",
    "concept_map",
    "execution",
)

COLORS = {
    "start": "#DCFCE7",
    "process": "#DBEAFE",
    "decision": "#FEF3C7",
    "end": "#FEE2E2",
    "concept": "#EDE9FE",
}


# ============================================================
# 2. VISUAL CURRICULUM
# ============================================================

VISUAL_CURRICULUM = {
    "Variables": {
        "concepts": {
            "beginner": [
                "Variable names",
                "Assignment",
                "Stored values",
            ],
            "intermediate": [
                "Reassignment",
                "Naming conventions",
                "Dynamic typing",
            ],
            "advanced": [
                "Object references",
                "Mutability",
                "Variable scope",
            ],
        },
        "steps": [
            "Assign x = 10",
            "Read value of x",
            "Calculate x + 5",
            "Output: 15",
        ],
        "code": "x = 10\nprint(x + 5)",
        "output": "15",
    },

    "Data Types": {
        "concepts": {
            "beginner": [
                "Integer",
                "Float",
                "String",
                "Boolean",
            ],
            "intermediate": [
                "Type conversion",
                "Type checking",
                "Arithmetic operations",
            ],
            "advanced": [
                "Mutable objects",
                "Immutable objects",
                "Type compatibility",
            ],
        },
        "steps": [
            "Create string '10'",
            "Convert using int()",
            "Add integer 5",
            "Output: 15",
        ],
        "code": "x = '10'\nprint(int(x) + 5)",
        "output": "15",
    },

    "Conditionals": {
        "concepts": {
            "beginner": [
                "If statement",
                "Else statement",
                "Comparison operators",
            ],
            "intermediate": [
                "Elif branches",
                "Logical operators",
                "Nested conditions",
            ],
            "advanced": [
                "Short-circuit evaluation",
                "Boolean expressions",
                "Complex decision logic",
            ],
        },
        "steps": [
            "Set score = 75",
            "Evaluate score >= 60",
            "Condition is True",
            "Output: Pass",
        ],
        "code": (
            "score = 75\n"
            "if score >= 60:\n"
            "    print('Pass')\n"
            "else:\n"
            "    print('Fail')"
        ),
        "output": "Pass",
    },

    "Loops": {
        "concepts": {
            "beginner": [
                "For loops",
                "While loops",
                "Range function",
            ],
            "intermediate": [
                "Nested loops",
                "Break statement",
                "Continue statement",
            ],
            "advanced": [
                "List comprehensions",
                "Enumerate and zip",
                "Iteration efficiency",
            ],
        },
        "steps": [
            "Initialize i = 0",
            "Print current value",
            "Increment i",
            "Repeat while i < 5",
        ],
        "code": (
            "i = 0\n"
            "while i < 5:\n"
            "    print(i)\n"
            "    i += 1"
        ),
        "output": "0\n1\n2\n3\n4",
    },

    "Functions": {
        "concepts": {
            "beginner": [
                "Function definition",
                "Parameters",
                "Return values",
            ],
            "intermediate": [
                "Default arguments",
                "Keyword arguments",
                "Local variables",
            ],
            "advanced": [
                "Recursion",
                "Higher-order functions",
                "Lambda functions",
            ],
        },
        "steps": [
            "Call add(3, 4)",
            "Receive parameters",
            "Calculate 3 + 4",
            "Return 7",
        ],
        "code": (
            "def add(a, b):\n"
            "    return a + b\n\n"
            "print(add(3, 4))"
        ),
        "output": "7",
    },

    "Lists and Dictionaries": {
        "concepts": {
            "beginner": [
                "List elements",
                "List indexing",
                "Dictionary keys",
                "Dictionary values",
            ],
            "intermediate": [
                "Collection methods",
                "Updating elements",
                "Dictionary iteration",
            ],
            "advanced": [
                "Comprehensions",
                "Nested collections",
                "Lookup efficiency",
            ],
        },
        "steps": [
            "Create dictionary",
            "Access key 'score'",
            "Retrieve value 90",
            "Output: 90",
        ],
        "code": (
            "student = {'score': 90}\n"
            "print(student['score'])"
        ),
        "output": "90",
    },
}


# ============================================================
# 3. REQUEST VALIDATION
# ============================================================


LEVEL_EXAMPLES = {'Variables': {'intermediate': {'code': 'x = 10\nx += 5\nprint(x)',
                                'output': '15',
                                'steps': ['Bind x to 10', 'Reassign x to 15', 'Print x']},
               'advanced': {'code': 'a = [1]\nb = a\nb.append(2)\nprint(a)',
                            'output': '[1, 2]',
                            'steps': ['Create list a',
                                      'Bind b to same object',
                                      'Append 2 through b',
                                      'Observe shared list a']}},
 'Data Types': {'intermediate': {'code': 'x = "12"\nprint(type(x).__name__)\nprint(int(x) + 3)',
                                 'output': 'str\n15',
                                 'steps': ['Create string x',
                                           'Inspect type: str',
                                           'Convert to int and add 3']},
                'advanced': {'code': 'a = [1]\nb = tuple(a)\na.append(2)\nprint(a, b)',
                             'output': '[1, 2] (1,)',
                             'steps': ['Create mutable list',
                                       'Create immutable tuple snapshot',
                                       'Append 2 to list',
                                       'Tuple remains unchanged']}},
 'Conditionals': {'intermediate': {'code': 'score = 75\n'
                                           'if score >= 90:\n'
                                           '    print("A")\n'
                                           'elif score >= 60:\n'
                                           '    print("Pass")\n'
                                           'else:\n'
                                           '    print("Fail")',
                                   'output': 'Pass',
                                   'steps': ['Set score = 75',
                                             'score >= 90 is False',
                                             'score >= 60 is True',
                                             'Print Pass']},
                  'advanced': {'code': 'x = 0\n'
                                       'if x != 0 and 10 / x > 2:\n'
                                       '    print("Yes")\n'
                                       'else:\n'
                                       '    print("Safe")',
                               'output': 'Safe',
                               'steps': ['Set x = 0',
                                         'x != 0 is False',
                                         'Skip division by short circuit',
                                         'Print Safe']}},
 'Loops': {'intermediate': {'code': 'for i in range(6):\n'
                                    '    if i == 1:\n'
                                    '        continue\n'
                                    '    if i == 4:\n'
                                    '        break\n'
                                    '    print(i)',
                            'output': '0\n2\n3',
                            'steps': ['i = 0: print 0',
                                      'i = 1: continue',
                                      'i = 2: print 2',
                                      'i = 3: print 3',
                                      'i = 4: break']},
           'advanced': {'code': 'squares = [i*i for i in range(5) if i % 2 == 0]\nprint(squares)',
                        'output': '[0, 4, 16]',
                        'steps': ['i = 0: append 0',
                                  'i = 1: skip',
                                  'i = 2: append 4',
                                  'i = 3: skip',
                                  'i = 4: append 16']}},
 'Functions': {'intermediate': {'code': 'def greet(name="Sam"):\n'
                                        '    return "Hi " + name\n'
                                        'print(greet())\n'
                                        'print(greet(name="Lee"))',
                                'output': 'Hi Sam\nHi Lee',
                                'steps': ['Define greet with default Sam',
                                          'Call greet(): use default',
                                          'Return Hi Sam',
                                          'Call with keyword name=Lee',
                                          'Return Hi Lee']},
               'advanced': {'code': 'def fact(n):\n'
                                    '    if n <= 1:\n'
                                    '        return 1\n'
                                    '    return n * fact(n-1)\n'
                                    'print(fact(3))',
                            'output': '6',
                            'steps': ['Call fact(3)',
                                      'Call fact(2)',
                                      'Call fact(1): base case returns 1',
                                      'fact(2) returns 2',
                                      'fact(3) returns 6']}},
 'Lists and Dictionaries': {'intermediate': {'code': 'scores = {"Ana": 80}\n'
                                                     'scores["Ana"] += 5\n'
                                                     'scores["Bo"] = 90\n'
                                                     'for name, score in scores.items():\n'
                                                     '    print(name, score)',
                                             'output': 'Ana 85\nBo 90',
                                             'steps': ['Create scores dictionary',
                                                       'Update Ana to 85',
                                                       'Insert Bo with 90',
                                                       'Iterate items: Ana 85',
                                                       'Iterate items: Bo 90']},
                            'advanced': {'code': 'rows = [[1, 2], [3, 4]]\n'
                                                 'flat = [x for row in rows for x in row]\n'
                                                 'print(flat)',
                                         'output': '[1, 2, 3, 4]',
                                         'steps': ['Visit first row',
                                                   'Append 1 then 2',
                                                   'Visit second row',
                                                   'Append 3 then 4']}}}

def get_visual_example(topic, difficulty):
    if difficulty == "beginner":
        return VISUAL_CURRICULUM[topic]
    return LEVEL_EXAMPLES[topic][difficulty]

def validate_visual_request(
    student_id,
    topic,
    diagram_type="flowchart",
    difficulty=None,
):
    """Validate visual learning requests."""

    if (
        not isinstance(student_id, str)
        or not student_id.strip()
    ):
        raise ValueError("Invalid student ID.")

    if (
        topic not in get_topics()
        or topic not in VISUAL_CURRICULUM
    ):
        raise ValueError(f"Invalid topic: {topic}")

    if diagram_type not in DIAGRAM_TYPES:
        raise ValueError(
            f"Invalid diagram type: {diagram_type}"
        )

    if (
        difficulty is not None
        and difficulty not in VALID_LEVELS
    ):
        raise ValueError(
            f"Invalid difficulty: {difficulty}"
        )

    return True


# ============================================================
# 4. GRAPHVIZ CONFIGURATION
# ============================================================

def create_graph(title):
    """Create a consistently styled diagram."""

    graph = Digraph("LearnPilot")

    graph.attr(
        rankdir="TB",
        label=title,
        labelloc="t",
        fontsize="18",
        fontname="Arial",
        bgcolor="white",
        pad="0.3",
        nodesep="0.4",
        ranksep="0.5",
    )

    graph.attr(
        "node",
        shape="box",
        style="rounded,filled",
        fontname="Arial",
        fontsize="12",
        color="#64748B",
        fontcolor="#0F172A",
        margin="0.18",
    )

    graph.attr(
        "edge",
        color="#64748B",
        fontname="Arial",
        fontsize="10",
    )

    return graph


def add_node(
    graph,
    node_id,
    label,
    kind="process",
):
    """Add a styled educational diagram node."""

    shape = {
        "start": "oval",
        "end": "oval",
        "decision": "diamond",
    }.get(kind, "box")

    graph.node(
        node_id,
        label,
        shape=shape,
        fillcolor=COLORS[kind],
    )


# ============================================================
# 5. FLOWCHART GENERATION
# ============================================================

def build_flowchart(topic, difficulty):
    """Generate a topic-specific flowchart."""

    graph = create_graph(
        f"{topic} - {difficulty.title()} Flowchart"
    )

    add_node(graph, "start", "Start", "start")
    add_node(graph, "end", "End", "end")

    if difficulty != "beginner":
        previous = "start"
        for index, step in enumerate(get_visual_example(topic, difficulty)["steps"]):
            node_id = f"step_{index}"
            add_node(graph, node_id, step)
            graph.edge(previous, node_id)
            previous = node_id
        graph.edge(previous, "end")
        return graph.source

    if topic == "Loops":

        add_node(graph, "init", "Initialize i = 0")

        add_node(
            graph,
            "condition",
            "i < 5?",
            "decision",
        )

        add_node(graph, "body", "print(i)")
        add_node(graph, "update", "i = i + 1")

        graph.edge("start", "init")
        graph.edge("init", "condition")

        graph.edge(
            "condition",
            "body",
            label="True",
        )

        graph.edge("body", "update")
        graph.edge("update", "condition")

        graph.edge(
            "condition",
            "end",
            label="False",
        )

    elif topic == "Conditionals":

        add_node(graph, "score", "Set score = 75")

        add_node(
            graph,
            "condition",
            "score >= 60?",
            "decision",
        )

        add_node(graph, "pass", "Print Pass")
        add_node(graph, "fail", "Print Fail")

        graph.edge("start", "score")
        graph.edge("score", "condition")

        graph.edge(
            "condition",
            "pass",
            label="True",
        )

        graph.edge(
            "condition",
            "fail",
            label="False",
        )

        graph.edge("pass", "end")
        graph.edge("fail", "end")

    else:

        previous = "start"

        for index, step in enumerate(
            VISUAL_CURRICULUM[topic]["steps"]
        ):

            node_id = f"step_{index}"

            add_node(graph, node_id, step)
            graph.edge(previous, node_id)

            previous = node_id

        graph.edge(previous, "end")

    return graph.source


# ============================================================
# 6. CONCEPT MAP GENERATION
# ============================================================

def build_concept_map(topic, difficulty):
    """Generate difficulty-specific concept maps."""

    graph = create_graph(
        f"{topic} - {difficulty.title()} Concept Map"
    )

    add_node(
        graph,
        "topic",
        topic,
        "concept",
    )

    concepts = VISUAL_CURRICULUM[
        topic
    ]["concepts"][difficulty]

    for index, concept in enumerate(concepts):

        node_id = f"concept_{index}"

        add_node(
            graph,
            node_id,
            concept,
        )

        graph.edge("topic", node_id)

    add_node(graph, "example", "Worked example", "concept")
    graph.edge("topic", "example")
    for index, step in enumerate(get_visual_example(topic, difficulty)["steps"]):
        node_id = f"example_{index}"
        add_node(graph, node_id, step)
        graph.edge("example", node_id)

    return graph.source


# ============================================================
# 7. EXECUTION DIAGRAM GENERATION
# ============================================================

def build_execution_diagram(topic, difficulty):
    """Visualize a predefined Python example."""

    graph = create_graph(
        f"{topic} - {difficulty.title()} Execution Diagram"
    )

    data = get_visual_example(topic, difficulty)

    add_node(
        graph,
        "start",
        "Python Program",
        "start",
    )

    previous = "start"

    if topic == "Loops" and difficulty == "beginner":

        steps = [
            f"Iteration {i + 1}: i = {i}"
            for i in range(5)
        ]

        steps.append(
            "i = 5: condition becomes False"
        )

    else:

        steps = data["steps"]

    for index, step in enumerate(steps):

        node_id = f"execution_{index}"

        add_node(graph, node_id, step)
        graph.edge(previous, node_id)

        previous = node_id

    add_node(
        graph,
        "output",
        "Output:\n" + data["output"],
        "end",
    )

    graph.edge(previous, "output")

    return graph.source


# ============================================================
# 8. PERSONALIZED REVISION GUIDANCE
# ============================================================

def build_visual_guidance(profile):
    """Recommend a visual learning strategy."""

    strategies = {
        "beginner": (
            "Follow each diagram step slowly. "
            "Explain every node in your own words "
            "before attempting the example."
        ),
        "intermediate": (
            "Trace the program manually. "
            "Predict outputs and compare alternative "
            "execution paths."
        ),
        "advanced": (
            "Analyze edge cases, efficiency and "
            "alternative implementation strategies."
        ),
    }

    return {
        "strategy": strategies[
            profile["difficulty"]
        ],
        "weak_concepts": profile["weak_concepts"],
        "previous_mistakes": profile["mistakes"],
        "recommended_action": profile["action"],
        "reason": profile["reason"],
    }


# ============================================================
# 9. MAIN VISUAL LEARNING AGENT
# ============================================================

def generate_visual_learning(
    student_id,
    topic,
    diagram_type="flowchart",
    difficulty=None,
    db_path=None,
):
    """Generate a personalized visual learning resource."""

    validate_visual_request(
        student_id,
        topic,
        diagram_type,
        difficulty,
    )

    profile = build_notes_profile(
        student_id,
        topic,
        difficulty=difficulty,
        db_path=db_path,
    )

    level = profile["difficulty"]

    builders = {
        "flowchart": build_flowchart,
        "concept_map": build_concept_map,
        "execution": build_execution_diagram,
    }

    diagram = builders[diagram_type](
        topic,
        level,
    )

    data = VISUAL_CURRICULUM[topic]

    return {
        "student_id": student_id.strip(),
        "topic": topic,
        "difficulty": level,
        "recommended_difficulty": (
            profile["recommended_difficulty"]
        ),
        "score": profile["score"],
        "diagram_type": diagram_type,
        "dot": diagram,
        "concepts": list(
            data["concepts"][level]
        ),
        "code": get_visual_example(topic, level)["code"],
        "expected_output": get_visual_example(topic, level)["output"],
        "guidance": build_visual_guidance(
            profile
        ),
        "grounding": "Built-in visual curriculum",
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
    }


# ============================================================
# 10. COMPLETE VISUAL LEARNING PACK
# ============================================================

def generate_visual_pack(
    student_id,
    topic,
    difficulty=None,
    db_path=None,
):
    """Generate all three supported diagram types."""

    return {
        diagram_type: generate_visual_learning(
            student_id,
            topic,
            diagram_type=diagram_type,
            difficulty=difficulty,
            db_path=db_path,
        )
        for diagram_type in DIAGRAM_TYPES
    }


# ============================================================
# 11. DOT FILE EXPORT
# ============================================================

def export_visual_dot(result):
    """Prepare a diagram for DOT file download."""

    if not isinstance(result, dict):
        raise ValueError("Invalid visual result.")

    dot = result.get("dot")

    if not isinstance(dot, str) or not dot.strip():
        raise ValueError("Diagram is missing.")

    topic = result.get("topic", "Python")

    safe_topic = "".join(
        char if char.isalnum() else "_"
        for char in topic
    ).strip("_").lower()

    difficulty = result.get(
        "difficulty",
        "beginner",
    )

    diagram_type = result.get(
        "diagram_type",
        "flowchart",
    )

    if difficulty not in VALID_LEVELS:
        raise ValueError("Invalid difficulty.")

    if diagram_type not in DIAGRAM_TYPES:
        raise ValueError("Invalid diagram type.")

    return {
        "filename": (
            f"learnpilot_{safe_topic}_"
            f"{difficulty}_{diagram_type}.dot"
        ),
        "content": dot,
        "mime": "text/vnd.graphviz",
    }


# ============================================================
# 12. AVAILABLE VISUAL FORMATS
# ============================================================

def get_diagram_types():
    return list(DIAGRAM_TYPES)


# ============================================================
# 13. MODULE VERIFICATION
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("LearnPilot AI 2.0 Visual Learning Agent")
    print("=" * 60)

    print("\nAvailable learning modules:")

    for index, topic in enumerate(get_topics(), 1):
        print(f"{index}. {topic}")

    print("\nAvailable diagram types:")

    for diagram_type in get_diagram_types():
        print("-", diagram_type)

    print("\nSupported difficulty levels:")

    for level in VALID_LEVELS:
        print("-", level.title())

    print("\nFlowchart generation: Available")
    print("Concept map generation: Available")
    print("Execution diagrams: Available")
    print("Student memory integration: Available")
    print("Adaptive visual guidance: Available")
    print("DOT export: Available")
    print("OpenAI API required: No")

    print("\nVisual Learning Agent loaded successfully.")
