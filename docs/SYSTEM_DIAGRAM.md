# LearnPilot AI — System Architecture Diagram

```mermaid
flowchart TD

    USER[Student or Evaluator]

    subgraph UI[Presentation Layer]
        APP[Streamlit Application]
        DASH[Dashboard and Assessment]
        TUTORUI[AI Tutor Interface]
        PERSONALUI[Personalized Learning]
        VISUALUI[Visual Learning Studio]
        ORCHUI[AI Learning Orchestrator]
    end

    subgraph ORCHESTRATION[Agent Orchestration]
        LG[Learning Decision Graph]
        RG[RAG Tutoring Graph]
        MG[Multi-Agent Learning Graph]
    end

    subgraph SERVICES[Specialized Learning Services]
        POLICY[Decision Policy]
        QUIZ[Adaptive Quiz]
        TUTOR[Adaptive Tutor]
        CHAT[Conversational Tutor]
        PERSONAL[Personalization Agent]
        NOTES[Study Notes Agent]
        VISUAL[Visual Learning Agent]
        PDF[PDF Export]
    end

    subgraph KNOWLEDGE[Intelligence and Knowledge]
        OPENAI[OpenAI API]
        RAG[Semantic Retrieval]
        CURRICULUM[Python Curriculum]
        KB[Educational Knowledge Base]
    end

    subgraph STORAGE[Data Persistence]
        SQLITE[(SQLite)]
        CHROMA[(ChromaDB)]
        MEMORY[Student Memory]
        HISTORY[Workflow History]
    end

    USER --> APP

    APP --- DASH
    APP --- TUTORUI
    APP --- PERSONALUI
    APP --- VISUALUI
    APP --- ORCHUI

    DASH --> LG
    DASH --> QUIZ
    TUTORUI --> TUTOR
    TUTORUI --> CHAT
    PERSONALUI --> PERSONAL
    VISUALUI --> VISUAL
    ORCHUI --> MG

    LG --> POLICY

    MG --> MEMORY
    MG --> LG
    MG --> QUIZ
    MG --> CHAT
    MG --> HISTORY

    TUTOR --> RG
    CHAT --> RG
    NOTES --> RG

    RG --> RAG
    RG --> OPENAI

    RAG --> CHROMA
    KB --> RAG

    QUIZ --> CURRICULUM
    QUIZ --> MEMORY
    PERSONAL --> CURRICULUM
    PERSONAL --> MEMORY

    CHAT --> MEMORY
    NOTES --> CURRICULUM
    VISUAL --> CURRICULUM
    VISUAL --> NOTES

    PDF --> NOTES
    PDF --> VISUAL

    MEMORY --> SQLITE
    HISTORY --> MEMORY
```

## Diagram Interpretation

This diagram represents the logical relationships between
LearnPilot AI application components.

It is based on the final Python module inventory and
identified module dependencies.

It does not represent the exact execution sequence of
every agent workflow.