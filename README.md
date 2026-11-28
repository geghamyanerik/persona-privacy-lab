# Persona Privacy Research Lab

A safe, local research application for studying how synthetic activity can change an inferred interest profile.

The project analyzes fictional browsing history, generates unrelated non-sensitive topics, builds a multi-day simulation plan, and measures profile diversity before and after the simulation. It can also send a small number of generated questions to a local Ollama model.

> **Safety boundary:** The application never signs in to accounts, controls ChatGPT, clicks websites, watches videos, or sends messages automatically. The user always decides what to paste and send.

## Research question

How does adding unrelated, non-sensitive activity change the category distribution of a synthetic interest profile?

This is a simulation and learning project. Its results do not prove that Google, ChatGPT, YouTube, or another real platform would update a user profile in the same way.

## Main features

- Synthetic browsing-history analysis
- Deterministic keyword analysis or optional local Ollama analysis
- LangGraph workflow with state, nodes, edges, and conditional routing
- Generation of safe, unrelated research topics
- Multi-day activity-plan simulation
- Optional execution of 1–10 questions with local `qwen2.5:3b`
- Normalized Shannon entropy diversity metrics
- SQLite experiment history
- FastAPI REST API and automatic documentation
- Interactive HTML, CSS, and JavaScript interface
- **Copy & open ChatGPT** workflow with manual user confirmation

## Architecture

```mermaid
flowchart TD
    A[Synthetic history] --> B[Analyze interests]
    B --> C[Generate safe topics]
    C --> D[Create simulation plan]
    D --> E{Ask local Ollama?}
    E -- Yes --> F[Collect local answers]
    E -- No --> G[Calculate metrics]
    F --> G
    G --> H[Save experiment in SQLite]
```

## Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend | FastAPI, Pydantic | REST API and data validation |
| Workflow | LangGraph | Research-step orchestration and conditional routing |
| Local AI | Ollama, `qwen2.5:3b` | Optional local analysis and generated-question answers |
| Database | SQLite | Experiment history and model results |
| Frontend | HTML, CSS, JavaScript | Interactive research interface |
| Environment | Python 3.12, uv | Reproducible installation and dependency management |

## Workflow

1. Enter a fictional browsing history.
2. Infer its main interest categories.
3. Generate unrelated, non-sensitive topics.
4. Build a multi-day simulated activity plan.
5. Optionally send a limited number of questions to local Ollama.
6. Calculate diversity before and after the simulation.
7. Save the experiment and results in SQLite.

## Windows installation

### Requirements

- Windows 10 or 11
- [`uv`](https://docs.astral.sh/uv/)
- Ollama, only if local-model features are needed
- Approximately 2 GB of free space for `qwen2.5:3b`

Use Python 3.12 for this project:

```powershell
cd persona-privacy-lab
uv python install 3.12
uv sync --python 3.12
uv run uvicorn main:app --reload
```

Open the application:

```text
http://127.0.0.1:8000
```

Open the FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

You can also start the project by opening `Start.bat`.

## Using the local Ollama model

Check that the model is installed:

```powershell
ollama list
```

If necessary, download it:

```powershell
ollama pull qwen2.5:3b
```

In the web interface:

1. Keep `qwen2.5:3b` as the model name.
2. Enable **Ask the local Ollama model**.
3. Select the number of questions to send. Start with `1` or `3` on a small computer.
4. Select **Run research workflow**.
5. View the answers under **Generated questions and model answers**.

The questions and answers stay on the local computer and are saved in `experiments.db`.

## Copying a generated question to ChatGPT

The simulation plan contains generated `query` actions. Each query has a **Copy & open ChatGPT** button.

To use it:

1. Run an experiment.
2. Open a day under **Simulation plan**.
3. Find a generated `query`.
4. Select **Copy & open ChatGPT**.
5. The application copies the question to the clipboard and opens `chatgpt.com` in a new browser tab.
6. In ChatGPT, press `Ctrl+V` to paste the question.
7. Press `Enter` to send it.

```text
Generated query → Copy & open ChatGPT → Ctrl+V → Enter
```

The application does **not** read ChatGPT cookies, enter account credentials, paste text into the website, or send the message. Pasting and sending remain manual user actions.

If the browser blocks the new tab, allow popups for `http://127.0.0.1:8000` and try again.

## Diversity metric

The application uses normalized Shannon entropy:

- `0` means one category strongly dominates the profile.
- `1` means the category distribution is highly balanced.
- `Diversity gain = after score − before score`.

A positive diversity gain means the simulated distribution became more balanced. It does not measure a real platform's private recommendation profile.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Check the application and database |
| `POST` | `/api/experiments` | Run and save a research simulation |
| `GET` | `/api/experiments` | List saved experiments |
| `GET` | `/api/experiments/{id}` | Retrieve one experiment |
| `DELETE` | `/api/experiments/{id}` | Delete one experiment |

## Tests

Run the automated tests:

```powershell
uv run pytest
```

The tests cover health checks, validation, experiment creation and retrieval, SQLite persistence, and the optional local-model workflow branch.

## Project structure

```text
persona-privacy-lab/
├── main.py              # FastAPI application and endpoints
├── workflow.py          # LangGraph workflow
├── research_engine.py   # Analysis, planning, Ollama, and metrics
├── database.py          # SQLite operations and migrations
├── schemas.py           # Pydantic request and response models
├── static/
│   ├── index.html       # User interface
│   ├── styles.css       # Visual design
│   └── app.js           # Frontend API calls and ChatGPT copy workflow
├── tests/               # Automated tests
├── pyproject.toml       # Dependencies and project configuration
├── uv.lock              # Locked dependency versions
└── Start.bat            # Windows launcher
```

## Limitations

- All profile changes are simulated.
- Keyword analysis can produce false-positive categories.
- Ollama response speed depends on the available CPU, RAM, and model.
- The project does not measure or modify a real account's private interest profile.
- ChatGPT interaction requires the user to paste and send each question manually.

## Responsible use

Use the project only with synthetic data or data you are authorized to process. Do not use it to automate third-party accounts, bypass platform protections, or generate sensitive profiles about real people.

