
"""
LearnPilot AI - Stage 9B
Educational Knowledge Base Indexing

Indexes six Python educational documents into ChromaDB.
Preserves existing indexed documents.
"""

import os
import tomllib
from pathlib import Path

from rag import (
    index_document,
    document_count,
    list_indexed_documents,
)


BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"

DOCUMENTS = {
    "01_python_variables.txt": "Variables",
    "02_python_data_types.txt": "Data Types",
    "03_python_conditionals.txt": "Conditionals",
    "04_python_loops.txt": "Loops",
    "05_python_functions.txt": "Functions",
    "06_python_lists_dictionaries.txt": "Lists and Dictionaries",
}


def load_api_key():
    """Load the API key without displaying it."""

    api_key = os.getenv("OPENAI_API_KEY")

    if api_key and api_key.strip():
        return api_key.strip()

    secrets_file = (
        BASE_DIR / ".streamlit" / "secrets.toml"
    )

    if secrets_file.exists():

        with secrets_file.open("rb") as file:
            secrets = tomllib.load(file)

        api_key = secrets.get("OPENAI_API_KEY")

        if isinstance(api_key, str) and api_key.strip():
            return api_key.strip()

    raise RuntimeError(
        "OpenAI API key was not found. "
        "Check your environment variables "
        "or Streamlit secrets configuration."
    )


def main():

    print("=" * 65)
    print("LEARNPILOT AI - EDUCATIONAL KNOWLEDGE BASE INDEXING")
    print("=" * 65)

    if not KNOWLEDGE_DIR.exists():
        raise FileNotFoundError(
            f"Knowledge base folder not found: {KNOWLEDGE_DIR}"
        )

    # Validate all documents before indexing.

    for filename in DOCUMENTS:

        path = KNOWLEDGE_DIR / filename

        if not path.is_file():
            raise FileNotFoundError(
                f"Missing educational document: {filename}"
            )

        if not path.read_bytes().strip():
            raise ValueError(
                f"Empty educational document: {filename}"
            )

    print("All six educational documents verified.")

    api_key = load_api_key()

    print("OpenAI API key loaded successfully.")

    before_count = document_count()

    print(f"\nChunks before indexing: {before_count}")

    existing_documents = list_indexed_documents()

    existing_sources = {
        str(item.get("source", ""))
        for item in existing_documents
    }

    indexed = 0
    skipped = 0
    failed = 0

    for filename, topic in DOCUMENTS.items():

        print("\n" + "-" * 65)
        print(f"Document: {filename}")
        print(f"Topic: {topic}")

        if filename in existing_sources:

            print("SKIPPED: Source already indexed.")

            skipped += 1

            continue

        try:

            file_path = KNOWLEDGE_DIR / filename

            result = index_document(
                filename=filename,
                file_bytes=file_path.read_bytes(),
                api_key=api_key,
                topic=topic,
                owner="shared",
            )

            # Verify the document appears in the database.

            current_documents = list_indexed_documents()

            found = any(
                item.get("source") == filename
                for item in current_documents
            )

            if not found:
                raise RuntimeError(
                    "Document was not found after indexing."
                )

            print(f"Indexing result: {result}")
            print("SUCCESS: Document indexed.")

            indexed += 1

        except Exception as error:

            print(
                f"FAILED: {type(error).__name__}"
            )

            failed += 1

    after_count = document_count()

    final_documents = list_indexed_documents()

    print("\n" + "=" * 65)
    print("INDEXING SUMMARY")
    print("=" * 65)

    print(f"Successfully indexed: {indexed}")
    print(f"Already indexed:      {skipped}")
    print(f"Failed:               {failed}")

    print(f"Chunks before:        {before_count}")
    print(f"Chunks after:         {after_count}")
    print(f"Additional chunks:    {after_count - before_count}")

    print("\nINDEXED DOCUMENTS")

    for item in final_documents:

        print(
            f"Source: {item.get('source', 'Unknown')} | "
            f"Topic: {item.get('topic', 'Unknown')} | "
            f"Chunks: {item.get('chunks', 'Unknown')}"
        )

    final_sources = {
        str(item.get("source", ""))
        for item in final_documents
    }

    missing = set(DOCUMENTS) - final_sources

    print("\n" + "=" * 65)

    if failed == 0 and not missing:

        print("EDUCATIONAL KNOWLEDGE BASE INDEXING COMPLETED.")

    else:

        print("INDEXING REQUIRES ATTENTION.")
        print(f"Missing documents: {sorted(missing)}")

        raise SystemExit(1)

    print("=" * 65)


if __name__ == "__main__":
    main()
