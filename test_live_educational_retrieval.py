"""
LearnPilot AI - Stage 9B
Live Educational RAG Retrieval Validation.

Tests actual OpenAI embeddings and ChromaDB retrieval.
Does not modify existing database records.
"""

import os
import sys
import tomllib
from pathlib import Path

from rag import (
    retrieve_documents,
    document_count,
    list_indexed_documents,
)


def load_api_key():
    key = os.getenv("OPENAI_API_KEY")

    if key:
        return key

    secrets_path = Path(".streamlit/secrets.toml")

    if secrets_path.exists():
        with secrets_path.open("rb") as file:
            secrets = tomllib.load(file)

        key = (
            secrets.get("OPENAI_API_KEY")
            or secrets.get("openai_api_key")
        )

        if key:
            return key

    raise RuntimeError(
        "OpenAI API key not found. "
        "Check your existing Streamlit configuration."
    )


TEST_CASES = [
    (
        "Variables",
        "What is a variable in Python?",
        "01_python_variables.txt",
    ),
    (
        "Data Types",
        "What is the difference between integers and floats?",
        "02_python_data_types.txt",
    ),
    (
        "Conditionals",
        "How does an if-else statement work?",
        "03_python_conditionals.txt",
    ),
    (
        "Loops",
        "What is the difference between for and while loops?",
        "04_python_loops.txt",
    ),
    (
        "Functions",
        "How do I define a Python function?",
        "05_python_functions.txt",
    ),
    (
        "Lists and Dictionaries",
        "What is the difference between a list and a dictionary?",
        "06_python_lists_dictionaries.txt",
    ),
]


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    api_key = load_api_key()

    print("=" * 65)
    print("LEARNPILOT AI - LIVE EDUCATIONAL RETRIEVAL")
    print("=" * 65)

    documents = list_indexed_documents()

    print(f"Total indexed documents: {len(documents)}")
    print(f"Total indexed chunks: {document_count()}")

    print("\nINDEXED DOCUMENTS")

    for document in documents:
        print(
            f"Source: {document.get('source')} | "
            f"Topic: {document.get('topic')} | "
            f"Chunks: {document.get('chunks')}"
        )

    passed = 0
    failed = 0
    irrelevant_results = 0

    for number, (topic, question, expected) in enumerate(
        TEST_CASES, start=1
    ):
        print("\n" + "=" * 65)
        print(f"TEST {number}: {topic}")
        print(f"Question: {question}")
        print(f"Expected source: {expected}")
        print("-" * 65)

        try:
            results = retrieve_documents(
                question=question,
                api_key=api_key,
                top_k=4,
                topic=topic,
                max_distance=0.55,
                owner="shared",
            )

            print(f"Retrieved chunks: {len(results)}")

            sources = []

            for index, result in enumerate(results, start=1):
                metadata = result.get("metadata") or {}

                source = str(
                    result.get("source")
                    or metadata.get("source")
                    or "Unknown"
                )

                sources.append(source)

                distance = result.get("distance", "N/A")

                content = (
                    result.get("text")
                    or result.get("content")
                    or result.get("document")
                    or ""
                )

                print(f"\nResult {index}")
                print(f"Source: {source}")
                print(f"Distance: {distance}")
                print(f"Preview: {str(content)[:250]}")

            allowed_sources = {expected.casefold()}
            if topic == "Loops":
                allowed_sources.add("07_python_loops_practice.txt")

            normalized_sources = {
                source.replace("\\", "/").rsplit("/", 1)[-1].casefold()
                for source in sources
            }
            expected_found = expected.casefold() in normalized_sources

            irrelevant_found = any(
                "cloud career copilot" in source.lower()
                for source in sources
            )

            correct_sources_only = bool(sources) and (
                normalized_sources <= allowed_sources
            )

            if irrelevant_found:
                irrelevant_results += 1

            if (
                expected_found
                and correct_sources_only
                and not irrelevant_found
            ):
                print("\nRESULT: PASSED")
                passed += 1
            else:
                print("\nRESULT: FAILED")
                failed += 1

                if not expected_found:
                    print("Expected educational source missing.")

                if not correct_sources_only:
                    print("Unexpected source or empty retrieval.")

                if irrelevant_found:
                    print("Unrelated document was retrieved.")

        except Exception as error:
            print(f"\nRESULT: ERROR - {error}")
            failed += 1

    print("\n" + "=" * 65)
    print("FINAL LIVE RETRIEVAL TEST SUMMARY")
    print("=" * 65)

    print(f"Total tests: {len(TEST_CASES)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Tests with unrelated PDF: {irrelevant_results}")

    success_rate = passed / len(TEST_CASES) * 100

    print(f"Success rate: {success_rate:.1f}%")

    if failed == 0:
        print("\nALL EDUCATIONAL RETRIEVAL TESTS PASSED.")
    else:
        print("\nRETRIEVAL REQUIRES FURTHER ATTENTION.")
        raise SystemExit(1)

    print("=" * 65)


if __name__ == "__main__":
    main()
