# LearnPilot AI

## Adaptive Multi-Agent Learning and Tutoring Platform

CS582 – Artificial Intelligence

## Project Overview

LearnPilot AI is an adaptive educational platform designed to
provide personalized Python programming instruction through
agentic AI, student memory, retrieval-augmented generation,
and coordinated learning workflows.

Unlike a conventional chatbot, LearnPilot AI evaluates
student performance, identifies learning weaknesses,
recommends appropriate activities, adjusts learning difficulty,
and maintains persistent learning history.

The platform combines deterministic learning decisions with
LLM-powered educational assistance.

## Main Features

- Interactive Streamlit web interface
- Personalized student profiles
- Diagnostic assessments
- Adaptive practice quizzes
- Automated learning recommendations
- Personalized AI-generated lessons
- Conversational AI tutoring
- Retrieval-Augmented Generation (RAG)
- ChromaDB educational knowledge retrieval
- Persistent SQLite student memory
- Curriculum mastery tracking
- Personalized learning roadmaps
- AI-generated study notes
- Visual learning diagrams
- Downloadable PDF learning materials
- Multi-agent learning orchestration
- Agent execution tracing
- Persistent workflow history
- Offline educational fallback mechanisms

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive user interface |
| LangGraph | Agent workflow orchestration |
| OpenAI API | Educational language generation |
| ChromaDB | Vector-based knowledge retrieval |
| SQLite | Persistent learning records |
| ReportLab | PDF generation |
| Graphviz | Educational diagrams |
| Pytest | Automated testing |

## Curriculum

The platform supports six Python programming topics:

1. Variables
2. Data Types
3. Conditionals
4. Loops
5. Functions
6. Lists and Dictionaries

## Agentic Architecture

LearnPilot AI contains three principal graph-based workflows:

- Learning Decision Graph
- Retrieval-Augmented Tutoring Graph
- Multi-Agent Learning Graph

Supporting educational services provide adaptive quizzes,
conversational tutoring, personalization, study notes,
visual learning, knowledge retrieval, and PDF generation.

## Installation

Clone or download the project repository.

Create a Python virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## API Configuration

For online AI features, configure an OpenAI API key locally.

Create the following file:

.streamlit/secrets.toml

Use your own API credentials and an available model.
Refer to docs/INSTALLATION.md for configuration details.

Never commit API credentials to a public repository.

## Run the Application

```bash
python -m streamlit run app.py
```

Open:

[http://localhost:8501](https://learnpilot-ai.streamlit.app)

## Application Navigation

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

## Automated Testing

Run:

```bash
python -m pytest -q
```

The previously recorded post-cleanup regression baseline
was 441 passing automated tests.

Live API connectivity and educational retrieval should
also be verified separately.

## Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [Architecture Diagram](docs/SYSTEM_DIAGRAM.md)
- [Agent Workflows](docs/AGENT_WORKFLOWS.md)
- [Agentic AI Implementation](docs/AGENTIC_AI_IMPLEMENTATION.md)
- [Installation Guide](docs/INSTALLATION.md)
- [User Guide](docs/USER_GUIDE.md)
- [Testing](docs/TESTING.md)
- [Security and Privacy](docs/SECURITY_AND_PRIVACY.md)
- [Demonstration Guide](docs/DEMO_GUIDE.md)

## Limitations

LearnPilot AI is an academic prototype.

Student profiles are not authenticated user accounts.
AI-generated educational content may contain inaccuracies.
Mastery estimates are heuristic rather than clinically or
educationally validated measurements.

Online AI features depend on API availability and configuration.
The application has not undergone a controlled study proving
improvements in student learning outcomes.

## Academic Purpose

This project demonstrates the practical integration of
agentic AI, adaptive learning, persistent memory,
retrieval-augmented generation, and educational automation.

Developed for CS582 – Artificial Intelligence.
## License

LearnPilot AI is distributed under the MIT License.

See the [LICENSE](LICENSE) file for details.
