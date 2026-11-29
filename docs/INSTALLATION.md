# Installation and Configuration

## Prerequisites

- Python compatible with the project dependencies
- Internet access for dependency installation
- OpenAI API credentials for online AI features
- Graphviz system installation where required for rendering

## Windows Installation

Open PowerShell in the project directory.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The requirements-lock.txt file records dependency versions
from the development environment.

## API Configuration

Create a local file:

.streamlit/secrets.toml

A typical configuration is:

```toml
OPENAI_API_KEY = "YOUR_OWN_API_KEY"
OPENAI_MODEL = "gpt-4.1-mini"
```

Confirm supported configuration names against get_api_key
and get_model in app.py and the existing environment example.

Use a model available to your OpenAI API account.

Never share the actual secrets file.

## Knowledge Base

The project includes educational knowledge base creation
and indexing utilities:

- create_educational_knowledge_base.py
- index_educational_knowledge_base.py

Review the educational documents before indexing or
publication.

Run the creation utility if the educational documents
are absent and its source confirms safe behavior:

```powershell
python create_educational_knowledge_base.py
```

With valid API configuration, run the indexing utility:

```powershell
python index_educational_knowledge_base.py
```

Embedding generation may incur API costs.

## Start the Application

```powershell
python -m streamlit run app.py
```

Open http://localhost:8501.

## Run Automated Tests

```powershell
python -m pytest -q
```

## Troubleshooting

### Module not found

Activate the correct virtual environment and reinstall
the required dependencies.

### API authentication failure

Check local credentials and account access.

### Empty knowledge retrieval

Verify the educational documents, indexing process,
embedding configuration and vector collection.

### Graphviz rendering failure

Verify the system Graphviz executable where required:

```powershell
dot -V
```

### Streamlit does not start

Confirm the project directory and dependency installation.

## Offline Operation

Some educational functionality has offline fallback support.
Online AI generation and embedding retrieval may be
unavailable without working API access.
