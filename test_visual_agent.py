
"""
Automated tests for LearnPilot AI 2.0
Adaptive Visual Learning Agent.
"""

import pytest

import visual_agent as visual

from curriculum import get_topics

from student_memory import (
    initialize_memory,
    record_attempt,
)


# ============================================================
# 1. TEST DATABASE
# ============================================================

@pytest.fixture
def db(tmp_path):

    path = tmp_path / "test_visual.db"

    initialize_memory(db_path=path)

    return path


# ============================================================
# 2. CURRICULUM COVERAGE
# ============================================================

def test_module_coverage():

    assert set(
        visual.VISUAL_CURRICULUM
    ) == set(get_topics())


@pytest.mark.parametrize("topic", get_topics())
def test_difficulty_coverage(topic):

    concepts = visual.VISUAL_CURRICULUM[
        topic
    ]["concepts"]

    assert set(concepts) == set(
        visual.VALID_LEVELS
    )

    for level in visual.VALID_LEVELS:

        assert concepts[level]


def test_diagram_types():

    assert visual.get_diagram_types() == [
        "flowchart",
        "concept_map",
        "execution",
    ]


# ============================================================
# 3. VALIDATION
# ============================================================

def test_valid_request():

    assert visual.validate_visual_request(
        "student_001",
        "Loops",
    ) is True


@pytest.mark.parametrize(
    "student_id",
    ["", "   ", None],
)
def test_invalid_student(student_id):

    with pytest.raises(ValueError):

        visual.validate_visual_request(
            student_id,
            "Loops",
        )


def test_invalid_topic():

    with pytest.raises(ValueError):

        visual.validate_visual_request(
            "student_001",
            "Invalid Topic",
        )


def test_invalid_diagram_type():

    with pytest.raises(ValueError):

        visual.validate_visual_request(
            "student_001",
            "Loops",
            diagram_type="invalid",
        )


def test_invalid_difficulty():

    with pytest.raises(ValueError):

        visual.validate_visual_request(
            "student_001",
            "Loops",
            difficulty="expert",
        )


# ============================================================
# 4. DIAGRAM GENERATION
# ============================================================

@pytest.mark.parametrize("topic", get_topics())
@pytest.mark.parametrize(
    "diagram_type",
    visual.DIAGRAM_TYPES,
)
def test_all_diagrams(
    db,
    topic,
    diagram_type,
):

    result = visual.generate_visual_learning(
        "student_001",
        topic,
        diagram_type=diagram_type,
        db_path=db,
    )

    assert result["topic"] == topic

    assert (
        result["diagram_type"]
        == diagram_type
    )

    assert "digraph" in result["dot"]
    assert "->" in result["dot"]
    assert result["code"]
    assert result["expected_output"]


def test_loop_flowchart(db):

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        db_path=db,
    )

    dot = result["dot"]

    assert "condition" in dot
    assert "True" in dot
    assert "False" in dot
    assert "update -> condition" in dot


def test_conditional_flowchart(db):

    result = visual.generate_visual_learning(
        "student_001",
        "Conditionals",
        db_path=db,
    )

    assert "True" in result["dot"]
    assert "False" in result["dot"]
    assert "Print Pass" in result["dot"]
    assert "Print Fail" in result["dot"]


def test_execution_output(db):

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        diagram_type="execution",
        db_path=db,
    )

    assert (
        result["expected_output"]
        == "0\n1\n2\n3\n4"
    )

    assert "Iteration 5" in result["dot"]


# ============================================================
# 5. ADAPTIVE LEARNING
# ============================================================

def test_new_student(db):

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        db_path=db,
    )

    assert result["difficulty"] == "beginner"
    assert result["score"] is None

    assert (
        result["guidance"]["recommended_action"]
        == "assess"
    )


@pytest.mark.parametrize(
    "score,level,action",
    [
        (0, "beginner", "reteach"),
        (40, "beginner", "reteach"),
        (60, "intermediate", "practice"),
        (75, "intermediate", "practice"),
        (90, "advanced", "advance"),
        (100, "advanced", "advance"),
    ],
)
def test_adaptive_visual_learning(
    db,
    score,
    level,
    action,
):

    record_attempt(
        "student_001",
        "Loops",
        score,
        db_path=db,
    )

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        diagram_type="concept_map",
        db_path=db,
    )

    assert result["difficulty"] == level
    assert result["score"] == score

    assert (
        result["guidance"]["recommended_action"]
        == action
    )


def test_manual_difficulty(db):

    record_attempt(
        "student_001",
        "Loops",
        40,
        db_path=db,
    )

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        difficulty="advanced",
        db_path=db,
    )

    assert result["difficulty"] == "advanced"

    assert (
        result["recommended_difficulty"]
        == "beginner"
    )


def test_different_concept_maps(db):

    beginner = visual.generate_visual_learning(
        "student_001",
        "Loops",
        diagram_type="concept_map",
        difficulty="beginner",
        db_path=db,
    )

    advanced = visual.generate_visual_learning(
        "student_001",
        "Loops",
        diagram_type="concept_map",
        difficulty="advanced",
        db_path=db,
    )

    assert beginner["dot"] != advanced["dot"]

    assert "For loops" in beginner["dot"]

    assert (
        "List comprehensions"
        in advanced["dot"]
    )


def test_student_isolation(db):

    record_attempt(
        "student_001",
        "Loops",
        90,
        db_path=db,
    )

    record_attempt(
        "student_002",
        "Loops",
        40,
        db_path=db,
    )

    first = visual.generate_visual_learning(
        "student_001",
        "Loops",
        db_path=db,
    )

    second = visual.generate_visual_learning(
        "student_002",
        "Loops",
        db_path=db,
    )

    assert first["difficulty"] == "advanced"
    assert second["difficulty"] == "beginner"


def test_topic_isolation(db):

    record_attempt(
        "student_001",
        "Variables",
        90,
        db_path=db,
    )

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        db_path=db,
    )

    assert result["score"] is None
    assert result["difficulty"] == "beginner"


# ============================================================
# 6. VISUAL LEARNING PACK
# ============================================================

def test_visual_pack(db):

    pack = visual.generate_visual_pack(
        "student_001",
        "Loops",
        db_path=db,
    )

    assert set(pack) == set(
        visual.DIAGRAM_TYPES
    )

    for result in pack.values():

        assert result["topic"] == "Loops"
        assert result["dot"]


# ============================================================
# 7. EXPORT TESTS
# ============================================================

def test_dot_export(db):

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        db_path=db,
    )

    exported = visual.export_visual_dot(
        result
    )

    assert (
        exported["filename"]
        == "learnpilot_loops_beginner_flowchart.dot"
    )

    assert exported["content"] == result["dot"]

    assert (
        exported["mime"]
        == "text/vnd.graphviz"
    )


def test_invalid_export():

    with pytest.raises(ValueError):

        visual.export_visual_dot(None)


def test_empty_export():

    with pytest.raises(ValueError):

        visual.export_visual_dot({
            "dot": ""
        })


def test_export_invalid_difficulty():

    with pytest.raises(ValueError):

        visual.export_visual_dot({
            "dot": "digraph Test {}",
            "difficulty": "invalid",
        })


# ============================================================
# 8. PERSONALIZED GUIDANCE
# ============================================================

@pytest.mark.parametrize(
    "difficulty",
    visual.VALID_LEVELS,
)
def test_visual_guidance(db, difficulty):

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        difficulty=difficulty,
        db_path=db,
    )

    guidance = result["guidance"]

    assert guidance["strategy"]
    assert "weak_concepts" in guidance
    assert "previous_mistakes" in guidance
    assert "recommended_action" in guidance


def test_offline_grounding(db):

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        db_path=db,
    )

    assert (
        result["grounding"]
        == "Built-in visual curriculum"
    )


def test_concept_copy(db):

    result = visual.generate_visual_learning(
        "student_001",
        "Loops",
        db_path=db,
    )

    result["concepts"].append("Modified")

    assert "Modified" not in (
        visual.VISUAL_CURRICULUM[
            "Loops"
        ]["concepts"]["beginner"]
    )


@pytest.mark.parametrize("topic", get_topics())
@pytest.mark.parametrize("difficulty", visual.VALID_LEVELS)
@pytest.mark.parametrize("diagram_type", visual.DIAGRAM_TYPES)
def test_stage7_all_variations(db, topic, difficulty, diagram_type):
    result = visual.generate_visual_learning("student_001", topic, diagram_type=diagram_type, difficulty=difficulty, db_path=db)
    example = visual.get_visual_example(topic, difficulty)
    assert result["code"] == example["code"]
    assert result["expected_output"] == example["output"]
    assert result["difficulty"] == difficulty
    assert "digraph" in result["dot"]
    assert "->" in result["dot"]

@pytest.mark.parametrize("topic", get_topics())
@pytest.mark.parametrize("diagram_type", visual.DIAGRAM_TYPES)
def test_stage7_distinct_levels(topic, diagram_type):
    builders = {"flowchart": visual.build_flowchart, "concept_map": visual.build_concept_map, "execution": visual.build_execution_diagram}
    diagrams = [builders[diagram_type](topic, level) for level in visual.VALID_LEVELS]
    assert len(set(diagrams)) == 3
    assert len({visual.get_visual_example(topic, level)["code"] for level in visual.VALID_LEVELS}) == 3

@pytest.mark.parametrize("topic", get_topics())
@pytest.mark.parametrize("difficulty", visual.VALID_LEVELS)
def test_stage7_example_output(topic, difficulty, capsys):
    # Execute only trusted, hardcoded curriculum examples, never student input.
    example = visual.get_visual_example(topic, difficulty)
    exec(compile(example["code"], "<curriculum>", "exec"), {})
    assert capsys.readouterr().out.rstrip("\n") == example["output"]
