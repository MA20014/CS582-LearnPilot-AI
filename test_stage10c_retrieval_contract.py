
"""Verify LearnPilot AI's topic-aware retrieval contract."""

from unittest.mock import Mock

import rag_graph


def test_retrieval_preserves_topic_and_query(monkeypatch):

    expected_sources = [
        {
            "source": "01_python_variables.txt",
            "chunk": 1,
            "text": "Variables store values.",
            "distance": 0.12,
            "topic": "variables",
        }
    ]

    mock_retrieval = Mock(
        return_value=expected_sources
    )

    monkeypatch.setattr(
        rag_graph,
        "retrieve_documents",
        mock_retrieval,
    )

    state = {
        "question": (
            "Explain variables to a beginner "
            "using my previous learning history."
        ),
        "retrieval_query": "Python variable assignment",
        "topic": "Variables",
        "level": "beginner",
        "lesson": "Variables store values.",
        "api_key": "fake-test-key",
        "model": "gpt-4.1-mini",
        "owner": "shared",
        "sources": [],
        "answer": "",
    }

    result = rag_graph.retrieval_node(state)

    mock_retrieval.assert_called_once_with(
        question="Python variable assignment",
        api_key="fake-test-key",
        top_k=4,
        topic="Variables",
        owner="shared",
    )

    assert result["sources"] == expected_sources


def test_retrieval_contract_failure_fallback(monkeypatch):

    mock_retrieval = Mock(
        side_effect=ConnectionError(
            "Simulated retrieval failure"
        )
    )

    monkeypatch.setattr(
        rag_graph,
        "retrieve_documents",
        mock_retrieval,
    )

    state = {
        "question": "Explain Python loops.",
        "retrieval_query": "Python for loops",
        "topic": "Loops",
        "level": "beginner",
        "lesson": "Loops repeat instructions.",
        "api_key": "fake-test-key",
        "model": "gpt-4.1-mini",
        "owner": "shared",
        "sources": [],
        "answer": "",
    }

    result = rag_graph.retrieval_node(state)

    mock_retrieval.assert_called_once_with(
        question="Python for loops",
        api_key="fake-test-key",
        top_k=4,
        topic="Loops",
        owner="shared",
    )

    assert result["sources"] == []
