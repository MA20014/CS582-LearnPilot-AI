
"""
LearnPilot AI - Knowledge Base Management Interface
Stage 9B: Enhanced RAG and Knowledge Management
"""

import hashlib
from pathlib import Path

import streamlit as st

from rag import (
    index_document,
    list_indexed_documents,
    document_count,
)


# ============================================================
# 1. CONFIGURATION
# ============================================================

CURRICULUM_TOPICS = [
    "Variables",
    "Data Types",
    "Conditionals",
    "Loops",
    "Functions",
    "Lists and Dictionaries",
]

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".md",
}

MAX_FILE_SIZE = 5 * 1024 * 1024


# ============================================================
# 2. DOCUMENT IDENTIFICATION
# ============================================================

def get_document_id(file_bytes):
    """Generate the same document ID used by rag.py."""

    return hashlib.sha256(
        file_bytes
    ).hexdigest()[:20]


def find_duplicate(file_bytes, documents):
    """Find an existing document with identical content."""

    document_id = get_document_id(file_bytes)

    for document in documents:

        if document.get("document_id") == document_id:
            return document

    return None


# ============================================================
# 3. FILE VALIDATION
# ============================================================

def validate_upload(filename, file_bytes, topic):

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            "Unsupported file format. Use PDF, TXT or MD."
        )

    if not file_bytes:
        raise ValueError(
            "The uploaded file is empty."
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError(
            "Maximum file size is 5 MB."
        )

    if topic not in CURRICULUM_TOPICS:
        raise ValueError(
            "Select a valid curriculum topic."
        )

    return True


# ============================================================
# 4. KNOWLEDGE BASE STATISTICS
# ============================================================

def calculate_statistics(documents):

    educational = [
        document
        for document in documents
        if document.get("category") == "educational"
    ]

    unclassified = [
        document
        for document in documents
        if document.get("category") != "educational"
    ]

    covered_topics = {
        str(document.get("topic", "")).lower()
        for document in educational
    }

    curriculum_topics = {
        topic.lower()
        for topic in CURRICULUM_TOPICS
    }

    covered_topics = (
        covered_topics & curriculum_topics
    )

    return {
        "total_documents": len(documents),

        "total_chunks": sum(
            int(document.get("chunks", 0))
            for document in documents
        ),

        "educational_documents": len(educational),

        "unclassified_documents": len(unclassified),

        "covered_topics": len(covered_topics),

        "total_topics": len(CURRICULUM_TOPICS),

        "coverage_percentage": round(
            len(covered_topics)
            / len(CURRICULUM_TOPICS)
            * 100,
            1,
        ),
    }


# ============================================================
# 5. SAFE DOCUMENT INDEXING
# ============================================================

def add_educational_document(
    filename,
    file_bytes,
    topic,
    api_key,
):

    validate_upload(
        filename,
        file_bytes,
        topic,
    )

    documents = list_indexed_documents()

    duplicate = find_duplicate(
        file_bytes,
        documents,
    )

    if duplicate is not None:

        return {
            "status": "duplicate",
            "source": duplicate["source"],
            "topic": duplicate["topic"],
            "chunks": duplicate["chunks"],
        }

    if not api_key:

        raise ValueError(
            "OpenAI API key is missing."
        )

    chunks = index_document(
        filename=filename,
        file_bytes=file_bytes,
        api_key=api_key,
        topic=topic,
        owner="shared",
    )

    return {
        "status": "indexed",
        "source": filename,
        "topic": topic,
        "chunks": chunks,
    }


# ============================================================
# 6. DISPLAY STATISTICS
# ============================================================

def render_statistics(documents):

    stats = calculate_statistics(documents)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Indexed Documents",
        stats["total_documents"],
    )

    col2.metric(
        "Indexed Chunks",
        stats["total_chunks"],
    )

    col3.metric(
        "Educational",
        stats["educational_documents"],
    )

    col4.metric(
        "Unclassified",
        stats["unclassified_documents"],
    )

    st.subheader("Curriculum Coverage")

    st.progress(
        stats["coverage_percentage"] / 100
    )

    st.caption(
        f'{stats["covered_topics"]} of '
        f'{stats["total_topics"]} curriculum topics '
        f'covered ({stats["coverage_percentage"]}%).'
    )


# ============================================================
# 7. DOCUMENT INVENTORY
# ============================================================

def render_document_inventory(documents):

    st.subheader("Indexed Document Library")

    category_filter = st.selectbox(
        "Filter documents",
        [
            "All Documents",
            "Educational",
            "Unclassified",
        ],
        key="kb_category_filter",
    )

    search = st.text_input(
        "Search documents",
        placeholder="Search by filename or topic",
        key="kb_document_search",
    ).strip().lower()

    filtered = []

    for document in documents:

        category = document.get(
            "category",
            "unclassified",
        )

        if (
            category_filter == "Educational"
            and category != "educational"
        ):
            continue

        if (
            category_filter == "Unclassified"
            and category == "educational"
        ):
            continue

        source = str(
            document.get("source", "")
        )

        topic = str(
            document.get("topic", "")
        )

        if search and search not in (
            source + " " + topic
        ).lower():
            continue

        filtered.append({
            "Document": source,
            "Topic": topic.title(),
            "Category": category.title(),
            "Chunks": document.get("chunks", 0),
        })

    if filtered:

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            f"Showing {len(filtered)} "
            f"of {len(documents)} documents."
        )

    else:

        st.info(
            "No documents match the selected filters."
        )


# ============================================================
# 8. TOPIC COVERAGE
# ============================================================

def render_topic_coverage(documents):

    st.subheader("Educational Topic Coverage")

    rows = []

    for topic in CURRICULUM_TOPICS:

        matches = [
            document
            for document in documents
            if (
                document.get("category") == "educational"
                and str(
                    document.get("topic", "")
                ).lower() == topic.lower()
            )
        ]

        rows.append({
            "Topic": topic,
            "Documents": len(matches),
            "Chunks": sum(
                document.get("chunks", 0)
                for document in matches
            ),
            "Status": (
                "Available"
                if matches
                else "Missing"
            ),
        })

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# 9. DOCUMENT UPLOAD INTERFACE
# ============================================================

def render_upload_interface(api_key):

    st.subheader("Upload Educational Material")

    st.write(
        "Add learning resources to the shared "
        "LearnPilot AI knowledge base."
    )

    st.warning(
        "Uploaded documents are shared across student "
        "profiles. Do not upload confidential or "
        "personal information."
    )

    uploaded = st.file_uploader(
        "Choose an educational document",
        type=["pdf", "txt", "md"],
        key="kb_educational_upload",
    )

    topic = st.selectbox(
        "Assign curriculum topic",
        CURRICULUM_TOPICS,
        key="kb_upload_topic",
    )

    st.caption(
        "Supported formats: PDF, TXT and Markdown. "
        "Maximum file size: 5 MB."
    )

    if uploaded is None:
        return

    file_bytes = uploaded.getvalue()

    st.write(
        f"**Selected document:** {uploaded.name}"
    )

    st.caption(
        f"File size: {len(file_bytes) / 1024:.2f} KB"
    )

    try:

        validate_upload(
            uploaded.name,
            file_bytes,
            topic,
        )

        duplicate = find_duplicate(
            file_bytes,
            list_indexed_documents(),
        )

    except Exception as exc:

        st.error(
            f"Unable to validate document: "
            f"{type(exc).__name__}"
        )

        return

    if duplicate:

        st.warning(
            "This document is already indexed."
        )

        st.write(
            f'Existing source: {duplicate["source"]}'
        )

        st.write(
            f'Existing topic: {duplicate["topic"]}'
        )

        st.write(
            f'Existing chunks: {duplicate["chunks"]}'
        )

        st.info(
            "Duplicate indexing has been prevented."
        )

        return

    if not api_key:

        st.error(
            "Configure your OpenAI API key "
            "before indexing documents."
        )

        return

    confirmed = st.checkbox(
        "I confirm that this document is suitable "
        "for the selected educational topic.",
        key="kb_upload_confirmation",
    )

    if st.button(
        "Index Educational Document",
        type="primary",
        disabled=not confirmed,
        key="kb_index_button",
    ):

        try:

            with st.spinner(
                "Extracting text and generating embeddings..."
            ):

                result = add_educational_document(
                    filename=uploaded.name,
                    file_bytes=file_bytes,
                    topic=topic,
                    api_key=api_key,
                )

            if result["status"] == "duplicate":

                st.warning(
                    "Document is already indexed."
                )

            else:

                st.session_state["kb_upload_message"] = (
                    f'{result["source"]} successfully '
                    f'indexed with {result["chunks"]} chunks.'
                )

                st.rerun()

        except ValueError as exc:

            st.error(str(exc))

        except Exception as exc:

            st.error(
                f"Document indexing failed: "
                f"{type(exc).__name__}. "
                "Check your API configuration and "
                "ChromaDB connection."
            )


# ============================================================
# 10. MAIN KNOWLEDGE BASE INTERFACE
# ============================================================

def render_knowledge_base(api_key):

    st.header("📚 Knowledge Base Manager")

    st.write(
        "Manage the educational resources used by "
        "LearnPilot AI's retrieval-augmented agents."
    )

    message = st.session_state.pop(
        "kb_upload_message",
        None,
    )

    if message:
        st.success(message)

    try:

        documents = list_indexed_documents()

        actual_chunks = document_count()

    except Exception as exc:

        st.error(
            "Unable to connect to the knowledge base: "
            f"{type(exc).__name__}"
        )

        return

    render_statistics(documents)

    if actual_chunks != calculate_statistics(
        documents
    )["total_chunks"]:

        st.warning(
            "The database chunk count differs from "
            "the document inventory count."
        )

    st.divider()

    library_tab, coverage_tab, upload_tab, about_tab = (
        st.tabs([
            "Document Library",
            "Topic Coverage",
            "Upload Document",
            "How RAG Works",
        ])
    )

    with library_tab:

        render_document_inventory(documents)

        if any(
            document.get("category") != "educational"
            for document in documents
        ):

            st.info(
                "Unclassified documents remain in the "
                "database. Topic-filtered educational "
                "retrieval is intended to exclude them."
            )

    with coverage_tab:

        render_topic_coverage(documents)

    with upload_tab:

        render_upload_interface(api_key)

    with about_tab:

        st.subheader(
            "Retrieval-Augmented Generation"
        )

        st.markdown("""
1. Upload an educational document.
2. Assign the document to a curriculum topic.
3. Extract and split the document text.
4. Generate OpenAI embeddings.
5. Store the embeddings in ChromaDB.
6. Retrieve relevant educational content.
7. Supply retrieved context to LearnPilot AI agents.
8. Generate personalized learning responses.
        """)

        st.info(
            "The knowledge base supports the "
            "Conversational Tutor, Adaptive Tutor "
            "and Study Notes Agent."
        )

        st.caption(
            "LearnPilot AI - Stage 9B Knowledge Management"
        )
