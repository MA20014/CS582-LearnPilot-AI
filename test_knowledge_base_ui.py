
"""Tests for LearnPilot AI knowledge base management."""

import pytest
import knowledge_base_ui as kb


# ============================================================
# 1. SAMPLE DOCUMENTS
# ============================================================

@pytest.fixture
def documents():

    return [
        {
            "document_id": kb.get_document_id(b"Variables"),
            "source": "variables.txt",
            "topic": "variables",
            "category": "educational",
            "chunks": 1,
        },
        {
            "document_id": kb.get_document_id(b"Loops"),
            "source": "loops.txt",
            "topic": "loops",
            "category": "educational",
            "chunks": 2,
        },
        {
            "document_id": "unrelated123",
            "source": "unrelated.pdf",
            "topic": "unclassified",
            "category": "unclassified",
            "chunks": 32,
        },
    ]


# ============================================================
# 2. DOCUMENT IDENTIFICATION
# ============================================================

def test_document_id():

    document_id = kb.get_document_id(b"Variables")

    assert len(document_id) == 20

    assert document_id == kb.get_document_id(
        b"Variables"
    )


def test_different_document_ids():

    assert (
        kb.get_document_id(b"Variables")
        != kb.get_document_id(b"Loops")
    )


def test_duplicate_detection(documents):

    duplicate = kb.find_duplicate(
        b"Variables",
        documents,
    )

    assert duplicate is not None

    assert duplicate["source"] == "variables.txt"


def test_nonduplicate_detection(documents):

    assert kb.find_duplicate(
        b"New document",
        documents,
    ) is None


# ============================================================
# 3. FILE VALIDATION
# ============================================================

@pytest.mark.parametrize(
    "filename",
    [
        "lesson.pdf",
        "lesson.txt",
        "lesson.md",
    ],
)
def test_valid_upload(filename):

    assert kb.validate_upload(
        filename,
        b"Educational content",
        "Variables",
    )


def test_invalid_extension():

    with pytest.raises(ValueError):

        kb.validate_upload(
            "lesson.exe",
            b"Content",
            "Variables",
        )


def test_empty_upload():

    with pytest.raises(ValueError):

        kb.validate_upload(
            "lesson.txt",
            b"",
            "Variables",
        )


def test_oversized_upload():

    with pytest.raises(ValueError):

        kb.validate_upload(
            "lesson.txt",
            b"x" * (kb.MAX_FILE_SIZE + 1),
            "Variables",
        )


def test_invalid_topic():

    with pytest.raises(ValueError):

        kb.validate_upload(
            "lesson.txt",
            b"Content",
            "Unknown Topic",
        )


# ============================================================
# 4. STATISTICS
# ============================================================

def test_statistics(documents):

    stats = kb.calculate_statistics(documents)

    assert stats["total_documents"] == 3

    assert stats["total_chunks"] == 35

    assert stats["educational_documents"] == 2

    assert stats["unclassified_documents"] == 1


def test_topic_coverage(documents):

    stats = kb.calculate_statistics(documents)

    assert stats["covered_topics"] == 2

    assert stats["total_topics"] == 6

    assert stats["coverage_percentage"] == 33.3


def test_empty_statistics():

    stats = kb.calculate_statistics([])

    assert stats["total_documents"] == 0

    assert stats["total_chunks"] == 0

    assert stats["coverage_percentage"] == 0


def test_complete_curriculum_coverage():

    documents = [
        {
            "topic": topic.lower(),
            "category": "educational",
            "chunks": 1,
        }
        for topic in kb.CURRICULUM_TOPICS
    ]

    stats = kb.calculate_statistics(documents)

    assert stats["covered_topics"] == 6

    assert stats["coverage_percentage"] == 100


# ============================================================
# 5. DOCUMENT INDEXING
# ============================================================

def test_successful_indexing(monkeypatch):

    calls = []

    monkeypatch.setattr(
        kb,
        "list_indexed_documents",
        lambda: [],
    )

    def fake_index(**kwargs):

        calls.append(kwargs)

        return 3

    monkeypatch.setattr(
        kb,
        "index_document",
        fake_index,
    )

    result = kb.add_educational_document(
        filename="lesson.txt",
        file_bytes=b"New educational material",
        topic="Functions",
        api_key="fake-test-key",
    )

    assert result["status"] == "indexed"

    assert result["chunks"] == 3

    assert len(calls) == 1

    assert calls[0]["topic"] == "Functions"

    assert calls[0]["owner"] == "shared"

    assert calls[0]["filename"] == "lesson.txt"

    assert calls[0]["file_bytes"] == (
        b"New educational material"
    )


def test_duplicate_prevents_api_call(
    monkeypatch,
    documents,
):

    monkeypatch.setattr(
        kb,
        "list_indexed_documents",
        lambda: documents,
    )

    def forbidden_index(**kwargs):

        pytest.fail(
            "Duplicate document must not be indexed."
        )

    monkeypatch.setattr(
        kb,
        "index_document",
        forbidden_index,
    )

    result = kb.add_educational_document(
        filename="renamed_variables.txt",
        file_bytes=b"Variables",
        topic="Variables",
        api_key="fake-test-key",
    )

    assert result["status"] == "duplicate"

    assert result["source"] == "variables.txt"


def test_missing_api_key(monkeypatch):

    monkeypatch.setattr(
        kb,
        "list_indexed_documents",
        lambda: [],
    )

    with pytest.raises(
        ValueError,
        match="API key",
    ):

        kb.add_educational_document(
            filename="lesson.txt",
            file_bytes=b"New lesson",
            topic="Loops",
            api_key="",
        )


def test_indexing_failure(monkeypatch):

    monkeypatch.setattr(
        kb,
        "list_indexed_documents",
        lambda: [],
    )

    def failed_index(**kwargs):

        raise RuntimeError(
            "Simulated indexing failure"
        )

    monkeypatch.setattr(
        kb,
        "index_document",
        failed_index,
    )

    with pytest.raises(RuntimeError):

        kb.add_educational_document(
            filename="lesson.txt",
            file_bytes=b"New lesson",
            topic="Functions",
            api_key="fake-test-key",
        )
