# LearnPilot AI — CS582 MVP

This is a runnable, **partial** implementation of the proposed tutoring agent.
It includes Streamlit, SQLite, LangGraph orchestration, a verified small question bank,
rule-based adaptive decisions, progress tracking, and optional LLM tutoring.

It does **not** yet include ChromaDB/RAG, LLM quiz generation, a trained mastery model,
real authentication, or a validated learning-effectiveness experiment.

## Setup

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (typically http://localhost:8501).
To enable the optional LLM, copy `.env.example` to `.env`, add your own OpenAI key,
and choose an API model available to your account. Do not publish keys.

## Demo

1. Enter `Demo Student`.
2. Visit Assessment, choose Loops, answer both questions incorrectly.
3. Inspect the agent recommendation and Agent Decisions page.
4. Retake the Loops quiz correctly; inspect the updated recommendation.
5. Check Progress and Learning Plan.

## Research limitations

Two questions per topic produce scores of only 0%, 50%, or 100%, so the
50–79% policy branch is only reachable at 50%. Add more items per topic for
meaningful mastery estimates. Current retrieval is a static lesson lookup,
not semantic RAG. LLM output may still be inaccurate; verify before use.
