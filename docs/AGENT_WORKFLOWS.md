# LearnPilot AI - Agent Workflows

## Overview

LearnPilot AI coordinates learning activities through
LangGraph workflows and specialized educational services.

## 1. Learning Decision Graph

Implementation: graph.py and agent.py

The learning decision workflow evaluates student quiz
performance and selects an appropriate learning action.

Identified functions:

- evaluate_student
- route_student
- relearn_agent
- practice_agent
- advance_agent
- run_learning_agent

Observed examples:

- 40%: Beginner, reteach
- 60%: Intermediate, practice
- 80% and 100%: Advanced, advance

The implementation in agent.py is the authoritative source
for exact decision thresholds.

## 2. Retrieval-Augmented Tutoring Graph

Implementation: rag_graph.py and rag.py

The tutoring workflow retrieves relevant educational
knowledge and uses it to support AI-generated explanations.

Identified graph components:

- TutorState
- retrieval_node
- teaching_node
- run_rag_tutor

ChromaDB supports educational document retrieval.
OpenAI supports natural-language educational generation.

Built-in curriculum material provides an alternative
when appropriate retrieval results are unavailable.

## 3. Multi-Agent Learning Graph

Implementation: multi_agent_graph.py

Identified agent functions:

| Agent | Responsibility |
|---|---|
| Memory Agent | Retrieve student learning context |
| Evaluation Agent | Evaluate learning performance |
| Planning Agent | Determine appropriate learning activities |
| Assessment Agent | Support diagnostic assessment |
| Practice Agent | Support additional practice |
| Challenge Agent | Support advanced learning activities |
| Summary Agent | Summarize workflow outcomes |

Additional workflow functions include:

- trace_event
- route_learning_activity
- build_multi_agent_graph
- run_multi_agent_workflow

## Conceptual Multi-Agent Workflow

```mermaid
flowchart TD
    A[Student selects topic] --> B[Memory Agent]
    B --> C[Evaluation Agent]
    C --> D[Planning Agent]
    D --> E{Learning requirement}
    E --> F[Assessment Agent]
    E --> G[Practice Agent]
    E --> H[Challenge Agent]
    F --> I[Summary Agent]
    G --> I
    H --> I
    I --> J[Workflow History]
```

This diagram describes the logical responsibilities.
The graph source code remains authoritative for exact
execution edges, state fields and routing conditions.

## 4. Supporting Educational Services

- Adaptive Quiz: adaptive_quiz.py
- Adaptive Tutor: adaptive_tutor.py
- Conversational Tutor: conversational_tutor.py
- Personalization: personalization_agent.py
- Study Notes: notes_agent.py
- Visual Learning: visual_agent.py
- PDF Export: pdf_agent.py
- Student Memory: student_memory.py
- Workflow History: workflow_history.py

These services extend the capabilities of the graph-based
agents without requiring every service to be an independent
autonomous LLM agent.
