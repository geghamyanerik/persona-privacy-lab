from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from database import (
    create_tables,
    delete_experiment,
    get_experiment,
    list_experiments,
    save_experiment,
)
from schemas import ExperimentCreate, ExperimentResponse, ExperimentSummary, HealthResponse
from workflow import run_research_workflow


BASE_DIR = Path(__file__).parent


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="Persona Privacy Research Lab",
    description="A safe local simulator for synthetic persona-diversification research.",
    version="0.1.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/api/health", response_model=HealthResponse)
def health() -> dict:
    return {
        "status": "ok",
        "database": "sqlite",
        "safety_mode": "simulation_only",
    }


@app.post(
    "/api/experiments",
    response_model=ExperimentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_experiment(payload: ExperimentCreate) -> dict:
    result = run_research_workflow(payload.model_dump())
    result["id"] = save_experiment(result)
    metrics = result["metrics"]
    result.update(
        baseline_diversity=metrics["baseline_diversity"],
        simulated_diversity=metrics["simulated_diversity"],
        diversity_gain=metrics["diversity_gain"],
    )
    return result


@app.get("/api/experiments", response_model=list[ExperimentSummary])
def get_experiments() -> list[dict]:
    return list_experiments()


@app.get("/api/experiments/{experiment_id}", response_model=ExperimentResponse)
def get_experiment_by_id(experiment_id: int) -> dict:
    experiment = get_experiment(experiment_id)
    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return experiment


@app.delete("/api/experiments/{experiment_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_experiment(experiment_id: int) -> Response:
    if not delete_experiment(experiment_id):
        raise HTTPException(status_code=404, detail="Experiment not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)

