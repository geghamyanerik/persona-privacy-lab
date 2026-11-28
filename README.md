# Persona Privacy Research Lab

A safe, local research project for studying how synthetic activity can change an inferred interest profile.

The application **does not open websites, log in to accounts, click ads, watch videos, or send automated messages**. It generates fictional data and simulates activity locally. This keeps the project suitable for learning, demonstrations, and portfolio use.

## What it demonstrates

- FastAPI REST endpoints and Pydantic validation
- A LangGraph workflow with state, nodes, and edges
- Optional local inference with Ollama
- An optional bounded step that sends 1-10 generated questions to local Ollama
- SQLite experiment history
- Persona-diversity metrics and an interactive frontend
- Clear safety boundaries for privacy research

## Workflow

1. Analyze a synthetic browsing history.
2. Infer its main interest categories.
3. Generate unrelated, non-sensitive research topics.
4. Build a multi-day simulated activity plan.
5. Calculate profile diversity before and after the simulation.
6. Save and compare experiments.

## Windows setup with `uv`

Use Python 3.12. Python 3.15 preview builds can cause binary-package and application-control problems.

```powershell
cd persona-privacy-lab
uv python install 3.12
uv sync --python 3.12
uv run uvicorn main:app --reload
```

Open: <http://127.0.0.1:8000>

API documentation: <http://127.0.0.1:8000/docs>

## Optional Ollama mode

The project starts in `mock` mode, so it works without downloading a model.

To use your local model:

```powershell
ollama list
ollama serve
```

Then select **Ollama** in the web interface. The default model is `qwen2.5:3b`.

To send generated research questions to the local model, enable **Ask the local
Ollama model** and choose a sample limit. The default is five questions so a
small computer is not asked to process the entire multi-day plan. Questions and
answers are saved with the experiment in local SQLite.

Each generated query also has a **Copy & open ChatGPT** button. It copies the
question and opens ChatGPT in a new tab. The user must paste and send the
question manually; the project never signs in, injects text, or submits a
message on the user's behalf.

## Tests

```powershell
uv run pytest
```

## Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Check the application and database |
| `POST` | `/api/experiments` | Run and save a research simulation |
| `GET` | `/api/experiments` | List saved experiments |
| `GET` | `/api/experiments/{id}` | Get one experiment |
| `DELETE` | `/api/experiments/{id}` | Delete one experiment |

## Research limitation

The diversity score measures the distribution of categories in simulated events. It does not prove that a real recommendation or tracking system would change in the same way.

