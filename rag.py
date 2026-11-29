
"""LearnPilot AI - Topic-aware educational RAG."""

from pathlib import Path
from io import BytesIO
import hashlib
import math
import re

import chromadb
from openai import OpenAI
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parent
DB_DIR = ROOT / "chroma_db"
COLLECTION_NAME = "learnpilot_lessons_v1"
EMBEDDING_MODEL = "text-embedding-3-small"

MAX_DISTANCE = 0.55

TOPIC_FILES = {
    "01_python_variables.txt": "Variables",
    "02_python_data_types.txt": "Data Types",
    "03_python_conditionals.txt": "Conditionals",
    "04_python_loops.txt": "Loops",
    "05_python_functions.txt": "Functions",
    "06_python_lists_dictionaries.txt": "Lists and Dictionaries",
}


def normalize_topic(topic):
    if not topic:
        return ""

    return re.sub(
        r"[^a-z0-9]+",
        " ",
        str(topic).lower(),
    ).strip()


def get_collection():
    client = chromadb.PersistentClient(
        path=str(DB_DIR)
    )

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def split_text(text, chunk_size=1000, overlap=150):
    if (
        chunk_size <= 0
        or overlap < 0
        or overlap >= chunk_size
    ):
        raise ValueError(
            "Invalid chunk size or overlap."
        )

    text = " ".join(text.split())

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])

        if end == len(text):
            break

        start = end - overlap

    return chunks


def extract_text(filename, file_bytes):
    suffix = Path(filename).suffix.lower()

    if suffix == ".pdf":
        reader = PdfReader(BytesIO(file_bytes))

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    if suffix in (".txt", ".md"):
        return file_bytes.decode("utf-8-sig")

    raise ValueError(
        "Supported formats: PDF, TXT, MD."
    )


def generate_embeddings(texts, api_key):
    if not texts:
        return []

    client = OpenAI(
        api_key=api_key,
        timeout=45.0,
        max_retries=1,
    )

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts,
    )

    return [
        item.embedding
        for item in sorted(
            response.data,
            key=lambda item: item.index,
        )
    ]


def index_document(
    filename,
    file_bytes,
    api_key,
    topic=None,
    owner="shared",
):
    """Index a document with educational metadata."""

    if len(file_bytes) > 5 * 1024 * 1024:
        raise ValueError(
            "Maximum file size is 5 MB."
        )

    if owner != "shared":
        raise ValueError(
            "This prototype supports only shared documents."
        )

    filename = Path(filename).name

    text = extract_text(filename, file_bytes)
    chunks = split_text(text)

    if not chunks:
        raise ValueError(
            "No text found. Scanned PDFs need OCR."
        )

    if len(chunks) > 150:
        raise ValueError(
            "Maximum 150 chunks per document."
        )

    selected_topic = topic or TOPIC_FILES.get(
        filename.lower()
    )

    topic_key = normalize_topic(selected_topic)

    category = (
        "educational"
        if topic_key
        else "unclassified"
    )

    digest = hashlib.sha256(
        file_bytes
    ).hexdigest()[:20]

    ids = [
        f"{digest}:{index}"
        for index in range(len(chunks))
    ]

    embeddings = generate_embeddings(
        chunks,
        api_key,
    )

    metadatas = [
        {
            "source": filename,
            "chunk": index + 1,
            "document_id": digest,
            "topic": topic_key or "unclassified",
            "category": category,
            "owner": "shared",
        }
        for index in range(len(chunks))
    ]

    collection = get_collection()

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return len(chunks)


def retrieve_documents(
    question,
    api_key,
    top_k=4,
    topic=None,
    max_distance=MAX_DISTANCE,
    owner="shared",
):
    """Retrieve relevant documents for a learning topic."""

    if not isinstance(question, str):
        raise ValueError(
            "Question must be a string."
        )

    if not question.strip():
        return []

    if top_k <= 0:
        return []

    if owner != "shared":
        raise ValueError(
            "Only shared retrieval is supported."
        )

    if not 0 <= max_distance <= 2:
        raise ValueError(
            "Invalid cosine distance threshold."
        )

    collection = get_collection()

    total = collection.count()

    if total == 0:
        return []

    topic_key = normalize_topic(topic)

    query_options = {}

    if topic_key:
        query_options["where"] = {
            "$and": [
                {"topic": topic_key},
                {"category": "educational"},
                {"owner": "shared"},
            ]
        }

        matching = collection.get(
            where=query_options["where"],
            include=[],
        )

        total = len(matching["ids"])

        if total == 0:
            return []

    retrieval_query = question.strip()

    if topic_key:
        retrieval_query = (
            f"Python programming. "
            f"Topic: {topic}. "
            f"{retrieval_query}"
        )

    embedding = generate_embeddings(
        [retrieval_query],
        api_key,
    )[0]

    result = collection.query(
        query_embeddings=[embedding],
        n_results=min(top_k, total),
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
        **query_options,
    )

    retrieved = []

    for text, metadata, distance in zip(
        result["documents"][0],
        result["metadatas"][0],
        result["distances"][0],
    ):
        if not text or not metadata:
            continue

        distance = float(distance)

        if not math.isfinite(distance):
            continue

        if distance > max_distance:
            continue

        retrieved.append({
            "text": text,
            "source": metadata.get(
                "source",
                "Unknown document",
            ),
            "chunk": metadata.get("chunk", 0),
            "distance": distance,
            "topic": metadata.get(
                "topic",
                "unclassified",
            ),
        })

    return retrieved


def document_count():
    """Return the number of indexed chunks."""

    return get_collection().count()


def list_indexed_documents():
    """Return an inventory without modifying records."""

    collection = get_collection()

    result = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in result["metadatas"] or []:
        if not metadata:
            continue

        document_id = metadata.get(
            "document_id",
            metadata.get("source", "unknown"),
        )

        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "source": metadata.get(
                    "source",
                    "Unknown",
                ),
                "topic": metadata.get(
                    "topic",
                    "unclassified",
                ),
                "category": metadata.get(
                    "category",
                    "unclassified",
                ),
                "chunks": 0,
            }

        documents[document_id]["chunks"] += 1

    return sorted(
        documents.values(),
        key=lambda item: item["source"],
    )
