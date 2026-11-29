# LearnPilot AI — System Architecture

## 1. Project Information

**Project Name:** LearnPilot AI — Adaptive Multi-Agent Learning and Tutoring Platform

**Course:** CS582 Artificial Intelligence

**Project Type:** Agentic AI Educational Application

**Contributors:**

- Mir Ahmad Ali
- S A Sabbirul Mohosin Naim
- Naveena Thalari
- Nada Azeez

## 2. Architecture Overview

LearnPilot AI is an adaptive educational platform designed to personalize the learning experience using agentic AI, persistent student memory, retrieval-augmented generation, adaptive assessments, and coordinated learning workflows.

The system combines deterministic educational decision policies with large language model capabilities. Instead of functioning solely as a conversational chatbot, LearnPilot AI evaluates student performance, identifies learning requirements, recommends appropriate activities, generates educational resources, and records learning progress.

The application is implemented using Python, Streamlit, LangGraph, OpenAI, ChromaDB, SQLite, ReportLab, and Graphviz.

## 3. Architectural Design Principles

The system follows the following design principles:

- Modular application architecture.
- Separation of user interface and learning services.
- Stateful graph-based orchestration.
- Persistent student learning history.
- Adaptive educational decision-making.
- Retrieval-grounded AI tutoring.
- Reusable curriculum and assessment components.
- Traceable workflow execution.
- Error handling and graceful recovery where implemented.
- Secure handling of API credentials.

## 4. Logical System Architecture

The application is organized into five logical architectural layers.

### 4.1 Presentation Layer

The presentation layer provides the Streamlit-based interface through which students interact with the application.

The interface includes:

1. Dashboard
2. Assessment
3. Learning Plan
4. AI Tutor
5. Knowledge Base
6. Practice Quiz
7. Progress
8. Agent Decisions
9. Visual Learning Studio
10. Personalized Learning
11. AI Learning Orchestrator

The primary entry point is app.py, supported by specialized user interface modules.

### 4.2 Agent Orchestration Layer

The orchestration layer uses LangGraph to represent stateful learning processes and coordinate educational activities.

The application contains three principal graph-based components:

- Learning Decision Graph
- Retrieval-Augmented Tutoring Graph
- Multi-Agent Learning Graph

Each component addresses a different aspect of the adaptive learning process.

### 4.3 Specialized Learning Services

The specialized learning services provide educational functionality, including:

- Adaptive quiz generation from a question bank.
- Assessment evaluation and feedback.
- Personalized lesson generation.
- Conversational tutoring.
- Student mastery analysis.
- Learning roadmap recommendations.
- Study note generation.
- Educational diagram generation.
- PDF export.

These services combine deterministic logic, curriculum information, student learning history, and AI-generated content where appropriate.

### 4.4 Intelligence and Retrieval Layer

The intelligence and retrieval layer integrates OpenAI language model capabilities with educational knowledge retrieval.

ChromaDB provides vector storage and semantic document retrieval. The RAG component retrieves relevant educational information to support grounded tutoring responses and study materials.

The system also includes curriculum-based educational resources and offline study note generation.

### 4.5 Data Persistence Layer

The data persistence layer maintains student learning records and workflow execution information.

SQLite supports structured persistence, including assessment attempts, agent decisions, student learning history, conversational records, and workflow history.

ChromaDB supports persistent educational document indexing and vector retrieval.

## 5. Graph-Based Architecture

### 5.1 Learning Decision Graph

**Implementation:** graph.py

**State Definition:** LearningState

The learning decision graph evaluates student performance and determines an appropriate educational action.

Its implementation includes:

- evaluate_student
- route_student
- relearn_agent
- practice_agent
- advance_agent
- run_learning_agent

The graph uses the decision policy defined in agent.py to support learning actions such as reteaching, additional practice, and advancement.

### 5.2 Retrieval-Augmented Tutoring Graph

**Implementation:** rag_graph.py

**State Definition:** TutorState

The retrieval-augmented tutoring graph coordinates educational retrieval and AI-generated teaching responses.

Its implementation includes:

- retrieval_node
- teaching_node
- run_rag_tutor

The graph connects the document retrieval functionality in rag.py with OpenAI language model capabilities.

The purpose of this component is to improve the relevance and grounding of educational responses.

### 5.3 Multi-Agent Learning Graph

**Implementation:** multi_agent_graph.py

**State Definition:** MultiAgentState

The multi-agent learning graph coordinates specialized learning activities using student information, curriculum requirements, adaptive assessments, and tutoring services.

The implementation includes:

- memory_agent
- evaluation_agent
- planning_agent
- route_learning_activity
- assessment_agent
- practice_agent
- challenge_agent
- summary_agent
- trace_event
- build_multi_agent_graph
- run_multi_agent_workflow

The workflow also integrates persistent execution history through workflow_history.py.

The agent roles and graph states support coordinated educational decision-making. Not every specialized agent requires an independent large language model call.

## 6. Application Module Inventory

The final application inventory contains 27 non-test Python modules.

### Presentation Modules

| Module | Responsibility |
|---|---|
| app.py | Main application entry point and navigation |
| ui_theme.py | Application styling and branding |
| conversational_ui.py | Conversational tutoring interface |
| knowledge_base_ui.py | Educational knowledge base interface |
| multi_agent_ui.py | Multi-agent orchestration interface |
| personalization_ui.py | Personalized learning dashboard |
| visual_ui.py | Visual learning interface |

### Orchestration Modules

| Module | Responsibility |
|---|---|
| graph.py | Adaptive learning decision graph |
| rag_graph.py | Retrieval-augmented tutoring graph |
| multi_agent_graph.py | Coordinated multi-agent workflow |

### Specialized Learning Modules

| Module | Responsibility |
|---|---|
| agent.py | Deterministic learning decision policy |
| adaptive_quiz.py | Adaptive quiz generation and evaluation |
| adaptive_tutor.py | Personalized lesson generation |
| conversational_tutor.py | Context-aware tutoring |
| personalization_agent.py | Mastery analysis and recommendations |
| notes_agent.py | Personalized study notes |
| visual_agent.py | Educational visualizations |

### Curriculum and Retrieval Modules

| Module | Responsibility |
|---|---|
| curriculum.py | Curriculum structure and prerequisites |
| content.py | Educational learning content |
| quiz_bank.py | Question bank and scoring |
| rag.py | Document indexing and semantic retrieval |
| create_educational_knowledge_base.py | Educational knowledge base creation |
| index_educational_knowledge_base.py | Knowledge base indexing |

### Persistence and Export Modules

| Module | Responsibility |
|---|---|
| database.py | SQLite database operations |
| student_memory.py | Persistent student learning memory |
| workflow_history.py | Workflow execution history |
| pdf_agent.py | Educational PDF generation |

## 7. Curriculum Architecture

LearnPilot AI provides a structured introductory Python curriculum consisting of six topics:

1. Variables
2. Data Types
3. Conditionals
4. Loops
5. Functions
6. Lists and Dictionaries

The curriculum module provides topic definitions, learning objectives, prerequisites, examples, curriculum context, and topic progression information.

The personalization component uses curriculum information and student learning records to generate recommendations and learning roadmaps.

## 8. Conceptual Learning Workflow

A typical learning cycle consists of the following activities:

1. The student selects a learning profile.
2. The student selects a curriculum topic.
3. The student completes an assessment.
4. The system evaluates the assessment.
5. The learning decision component determines an appropriate action.
6. Student learning records are updated.
7. Personalized tutoring, practice, or advancement is recommended.
8. The student accesses the recommended educational activity.
9. Subsequent assessments provide additional performance information.
10. Learning recommendations are updated using the available student history.

This represents a conceptual learning cycle rather than the exact execution order of every LangGraph workflow.

## 9. Student Memory Architecture

The student memory component supports persistent learning context.

Its responsibilities include:

- Recording assessment attempts.
- Retrieving assessment history.
- Identifying previous mistakes.
- Identifying weak concepts.
- Retrieving student progress.
- Recording conversational messages.
- Retrieving conversational history.
- Constructing student learning context.

The application uses student memory to support personalized learning recommendations and context-aware educational services.

Student profiles are prototype identifiers and are not authenticated user accounts.

## 10. Retrieval-Augmented Generation Architecture

The RAG subsystem supports educational document processing and retrieval.

The implementation includes functionality for:

- Document text extraction.
- Topic normalization.
- Text chunking.
- Embedding generation.
- Document indexing.
- Semantic retrieval.
- Indexed document inventory.
- Retrieval-grounded AI tutoring.

The knowledge base contains educational material associated with the six supported Python curriculum topics.

Retrieval grounding can improve response relevance, but it does not guarantee factual correctness or eliminate hallucinations.

## 11. Personalized Learning Architecture

The personalization component uses available student performance records and curriculum information to construct a learning profile.

Its implementation includes:

- Mastery calculation.
- Mastery classification.
- Learning action determination.
- Difficulty determination.
- Prerequisite analysis.
- Resource recommendations.
- Learning roadmap generation.
- Next-topic recommendations.

The mastery component uses implemented calculation and decision logic. It should not be described as a separately trained machine learning prediction model.

## 12. Educational Resource Generation

LearnPilot AI supports multiple educational resource formats.

### Study Notes

The notes agent generates educational study materials using curriculum context, student learning profiles, and retrieval-supported content where available.

Offline study note generation is also included.

### Visual Learning

The visual agent supports educational diagrams, including flowcharts, concept maps, and execution diagrams.

Graphviz is used to support diagram construction.

### PDF Export

The PDF agent converts educational learning materials into downloadable documents.

ReportLab supports PDF construction, while Graphviz and Pillow support visual processing where applicable.

## 13. Workflow Traceability

The multi-agent workflow includes execution tracing and persistent workflow history.

The workflow history component supports:

- Saving workflow executions.
- Retrieving previous workflows.
- Retrieving workflow details.
- Generating workflow statistics.

These capabilities improve the transparency of agentic learning activities and help demonstrate the system's decision-making processes.

## 14. Development Environment

The recorded development environment includes:

| Technology | Version |
|---|---|
| Python | 3.13.1 |
| Streamlit | 1.67.0 |
| OpenAI SDK | 2.54.0 |
| LangGraph | 1.2.20 |
| ChromaDB | 1.5.9 |
| ReportLab | 5.1.2 |
| pytest | 9.2.0 |
| Graphviz Python package | 0.21 |
| Pandas | 2.3.3 |
| Plotly | 6.9.0 |
| Pillow | 13.0.0 |
| PyPDF | 7.0.1 |

These versions describe the recorded development environment. Independent clean installation compatibility is subject to final installation verification.

## 15. Testing Architecture

The final test inventory contains 22 automated test files.

The post-cleanup regression testing baseline recorded on November 29, 2026, consists of 441 passing automated tests.

Testing areas include adaptive assessments, tutoring, curriculum functionality, learning graphs, knowledge retrieval, student memory, visual learning, PDF generation, workflow execution tracking, API failure handling, and offline recovery.

The automated test results demonstrate the behavior covered by the implemented test suite. They do not establish production readiness or scientifically validated educational effectiveness.

## 16. Security and Privacy Considerations

The project uses repository exclusion rules to protect private configuration files, local databases, vector storage, generated materials, and development backups.

API credentials must not be committed to a public repository.

Student learning records and local vector databases should remain private unless explicitly reviewed and approved for distribution.

The current application uses prototype student profiles rather than production authentication and authorization.

## 17. Known Architectural Limitations

- Student profiles are not authenticated accounts.
- AI-generated educational content may contain inaccuracies.
- Learning effectiveness has not been validated through a controlled educational experiment.
- Mastery calculations are heuristic rather than a separately trained prediction model.
- Live AI functionality depends on API availability and valid credentials.
- Production deployment would require additional security, scalability, and privacy controls.
- Clean installation portability requires separate verification.

## 18. Conclusion

LearnPilot AI demonstrates how agentic AI can be applied to personalized education through the integration of graph-based orchestration, adaptive assessment, student memory, retrieval-augmented tutoring, personalized recommendations, educational resource generation, and workflow traceability.

Its modular architecture provides a foundation for future improvements, including authenticated student accounts, expanded curriculum coverage, more sophisticated mastery modeling, and formal educational effectiveness evaluation.

The architecture documented here reflects the implemented module inventory and observed project testing results rather than unimplemented production capabilities.