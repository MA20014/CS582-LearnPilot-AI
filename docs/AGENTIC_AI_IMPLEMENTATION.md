# Agentic AI Implementation

## Purpose

LearnPilot AI demonstrates goal-oriented educational
automation through coordinated agents, persistent memory,
adaptive decision-making and external knowledge retrieval.

## Agentic Characteristics

### Perception

The application receives student-selected topics,
assessment answers, quiz scores and tutoring questions.

### Memory

Student learning attempts, previous mistakes, weak
concepts and conversation history provide learning context.

### Decision-Making

The learning decision policy evaluates student performance
and recommends appropriate learning activities.

### Planning

Personalization and orchestration components determine
learning priorities, recommended resources and next steps.

### Action

The system generates quizzes, tutoring responses,
learning roadmaps, visual diagrams and study materials.

### Feedback

New assessment results provide updated information
for subsequent learning recommendations.

### Collaboration

LangGraph coordinates multiple functional agent roles
through shared workflow state and conditional routing.

### Tool Integration

The application integrates OpenAI, ChromaDB, SQLite,
Graphviz and ReportLab to perform specialized tasks.

### Traceability

Agent decisions, execution traces and workflow history
support inspection of learning recommendations.

## Agentic Learning Cycle

```mermaid
flowchart LR
    A[Student Input] --> B[Memory]
    B --> C[Evaluation]
    C --> D[Planning]
    D --> E[Learning Activity]
    E --> F[Feedback]
    F --> B
```

The diagram represents the recurring learning process
across student interactions, not necessarily a single
continuously executing graph.

## Hybrid Intelligence

The application combines deterministic learning policies
with language-model-based educational generation.

This approach allows important educational decisions
to remain interpretable while supporting flexible
natural-language explanations.

## Distinction from Traditional Chatbots

A traditional chatbot primarily responds to user prompts.

LearnPilot AI additionally maintains learning context,
evaluates performance, recommends learning actions,
coordinates specialized services and records progress.

## Autonomy Boundaries

The application operates within a defined Python
curriculum and user-initiated learning activities.

It does not claim unrestricted autonomy, general-purpose
reasoning, or independently validated teaching effectiveness.
