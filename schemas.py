from typing import Literal

from pydantic import BaseModel, Field, field_validator


Provider = Literal["mock", "ollama"]


class ExperimentCreate(BaseModel):
    name: str = Field(default="My first experiment", min_length=1, max_length=100)
    synthetic_history: list[str] = Field(min_length=3, max_length=50)
    topic_count: int = Field(default=5, ge=2, le=8)
    days: int = Field(default=7, ge=1, le=30)
    actions_per_day: int = Field(default=7, ge=3, le=12)
    provider: Provider = "mock"
    model: str = Field(default="qwen2.5:3b", min_length=1, max_length=100)
    run_local_model: bool = False
    model_sample_limit: int = Field(default=5, ge=1, le=10)

    @field_validator("synthetic_history")
    @classmethod
    def clean_history(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values if value.strip()]
        if len(cleaned) < 3:
            raise ValueError("Provide at least three non-empty synthetic history items")
        return cleaned


class ExperimentSummary(BaseModel):
    id: int
    name: str
    provider: str
    model: str
    created_at: str
    baseline_diversity: float
    simulated_diversity: float
    diversity_gain: float


class ExperimentResponse(ExperimentSummary):
    status: str
    synthetic_history: list[str]
    inferred_profile: dict
    noise_topics: list[dict]
    daily_plan: list[dict]
    model_results: list[dict]
    warnings: list[str] = []
    metrics: dict


class HealthResponse(BaseModel):
    status: str
    database: str
    safety_mode: str

