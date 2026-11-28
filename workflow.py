from datetime import datetime, timezone
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from research_engine import (
    analyze_with_ollama,
    build_daily_plan,
    calculate_metrics,
    choose_safe_topics,
    infer_categories,
    profile_from_counts,
    run_local_model_samples,
)


class ResearchState(TypedDict, total=False):
    name: str
    synthetic_history: list[str]
    topic_count: int
    days: int
    actions_per_day: int
    provider: str
    model: str
    run_local_model: bool
    model_sample_limit: int
    status: str
    created_at: str
    baseline_counts: Any
    inferred_profile: dict
    noise_topics: list[dict]
    daily_plan: list[dict]
    model_results: list[dict]
    metrics: dict
    warnings: list[str]


def analyze_profile(state: ResearchState) -> dict:
    counts = infer_categories(state["synthetic_history"])
    warnings: list[str] = []
    profile = profile_from_counts(counts)
    if state["provider"] == "ollama":
        try:
            profile = analyze_with_ollama(state["synthetic_history"], state["model"])
        except Exception as error:
            warnings.append(f"Ollama analysis failed; deterministic analysis was used: {error}")
    return {"baseline_counts": counts, "inferred_profile": profile, "warnings": warnings}


def generate_topics(state: ResearchState) -> dict:
    existing = {item["name"].lower() for item in state["inferred_profile"].get("categories", [])}
    topics = choose_safe_topics(existing, state["topic_count"])
    return {"noise_topics": topics}


def create_plan(state: ResearchState) -> dict:
    return {
        "daily_plan": build_daily_plan(
            state["noise_topics"], state["days"], state["actions_per_day"]
        )
    }


def execute_local_samples(state: ResearchState) -> dict:
    results, new_warnings = run_local_model_samples(
        state["daily_plan"], state["model"], state["model_sample_limit"]
    )
    return {
        "model_results": results,
        "warnings": [*state.get("warnings", []), *new_warnings],
    }


def route_after_plan(state: ResearchState) -> str:
    return "execute_local_samples" if state.get("run_local_model") else "evaluate_simulation"


def evaluate_simulation(state: ResearchState) -> dict:
    return {
        "metrics": calculate_metrics(state["baseline_counts"], state["daily_plan"]),
        "status": "completed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


builder = StateGraph(ResearchState)
builder.add_node("analyze_profile", analyze_profile)
builder.add_node("generate_safe_topics", generate_topics)
builder.add_node("create_simulation_plan", create_plan)
builder.add_node("execute_local_samples", execute_local_samples)
builder.add_node("evaluate_simulation", evaluate_simulation)
builder.add_edge(START, "analyze_profile")
builder.add_edge("analyze_profile", "generate_safe_topics")
builder.add_edge("generate_safe_topics", "create_simulation_plan")
builder.add_conditional_edges(
    "create_simulation_plan",
    route_after_plan,
    {
        "execute_local_samples": "execute_local_samples",
        "evaluate_simulation": "evaluate_simulation",
    },
)
builder.add_edge("execute_local_samples", "evaluate_simulation")
builder.add_edge("evaluate_simulation", END)

research_graph = builder.compile()


def run_research_workflow(payload: dict) -> dict:
    result = research_graph.invoke(
        {**payload, "status": "running", "warnings": [], "model_results": []}
    )
    result.pop("baseline_counts", None)
    return result

