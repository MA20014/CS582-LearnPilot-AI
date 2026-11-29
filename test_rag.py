
"""Tests for LearnPilot RAG integration."""

from unittest.mock import patch, MagicMock

import chromadb
import pytest

from rag import (
    split_text,
    extract_text,
    index_document,
    retrieve_documents,
)
from rag_graph import run_rag_tutor


def test_split_text():
    text = "A" * 1600

    result = split_text(
        text,
        chunk_size=1000,
        overlap=150,
    )

    assert len(result) == 2
    assert len(result[0]) == 1000
    assert result[0][-150:] == result[1][:150]


def test_empty_document():
    result = split_text("")

    assert result == []


def test_text_extraction():
    data = b"Python variables store values."

    result = extract_text(
        "lesson.txt",
        data,
    )

    assert result == "Python variables store values."


def test_markdown_extraction():
    data = b"# Python Loops\nLoops repeat actions."

    result = extract_text(
        "lesson.md",
        data,
    )

    assert "Loops repeat actions" in result


def test_invalid_format():
    with pytest.raises(ValueError):
        extract_text(
            "image.png",
            b"not an image",
        )


def test_invalid_chunk_settings():
    with pytest.raises(ValueError):
        split_text(
            "hello",
            chunk_size=100,
            overlap=100,
        )


def test_index_and_retrieve(tmp_path):
    client = chromadb.PersistentClient(
        path=str(tmp_path / "chroma")
    )

    collection = client.get_or_create_collection(
        "test_lessons",
        metadata={"hnsw:space": "cosine"},
    )

    fake_embedding = [0.1, 0.2, 0.3, 0.4]

    with patch(
        "rag.get_collection",
        return_value=collection,
    ), patch(
        "rag.generate_embeddings",
        side_effect=lambda texts, key: [
            fake_embedding for _ in texts
        ],
    ):
        count = index_document(
            filename="variables.txt",
            file_bytes=(
                b"Python variables store values. "
                b"Example: age = 20."
            ),
            api_key="fake-test-key",
        )

        assert count >= 1
        assert collection.count() == count

        results = retrieve_documents(
            question="What is a Python variable?",
            api_key="fake-test-key",
        )

        assert len(results) >= 1
        assert results[0]["source"] == "variables.txt"
        assert "variables" in results[0]["text"]


def test_rag_graph():
    fake_response = MagicMock()

    fake_response.output_text = (
        "A Python variable stores a value. "
        "Example: age = 20."
    )

    fake_client = MagicMock()
    fake_client.responses.create.return_value = fake_response

    fake_sources = [
        {
            "text": "Variables store values.",
            "source": "variables.txt",
            "chunk": 1,
            "distance": 0.1,
        }
    ]

    with patch(
        "rag_graph.retrieve_documents",
        return_value=fake_sources,
    ), patch(
        "rag_graph.OpenAI",
        return_value=fake_client,
    ):
        answer, sources = run_rag_tutor(
            question="What is a variable?",
            topic="Variables",
            level="beginner",
            lesson="Variables store values.",
            api_key="fake-test-key",
        )

    assert "variable" in answer.lower()
    assert len(sources) == 1
    assert sources[0]["source"] == "variables.txt"

    fake_client.responses.create.assert_called_once()


def test_rag_fallback():
    fake_response = MagicMock()
    fake_response.output_text = (
        "The verified lesson explains variables."
    )

    fake_client = MagicMock()
    fake_client.responses.create.return_value = fake_response

    with patch(
        "rag_graph.retrieve_documents",
        return_value=[],
    ), patch(
        "rag_graph.OpenAI",
        return_value=fake_client,
    ):
        answer, sources = run_rag_tutor(
            question="Explain variables",
            topic="Variables",
            level="beginner",
            lesson="Variables store values.",
            api_key="fake-test-key",
        )

    assert sources == []
    assert "verified lesson" in answer.lower()
