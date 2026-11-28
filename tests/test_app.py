from fastapi.testclient import TestClient

from main import app
import workflow


SAMPLE = {
    "name": "Test experiment",
    "synthetic_history": [
        "Learn Python FastAPI",
        "Build an SQL database",
        "Read about LangGraph agents",
        "Try a local Ollama model",
    ],
    "topic_count": 3,
    "days": 2,
    "actions_per_day": 3,
    "provider": "mock",
    "model": "qwen2.5:3b",
    "run_local_model": False,
    "model_sample_limit": 3,
}


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["safety_mode"] == "simulation_only"


def test_create_and_read_experiment() -> None:
    with TestClient(app) as client:
        created = client.post("/api/experiments", json=SAMPLE)
        assert created.status_code == 201
        body = created.json()
        assert body["status"] == "completed"
        assert len(body["daily_plan"]) == 2
        assert body["metrics"]["simulated_action_count"] == 6
        assert body["model_results"] == []

        fetched = client.get(f"/api/experiments/{body['id']}")
        assert fetched.status_code == 200
        assert fetched.json()["name"] == "Test experiment"


def test_validation_requires_three_history_items() -> None:
    invalid = {**SAMPLE, "synthetic_history": ["one", "two"]}
    with TestClient(app) as client:
        response = client.post("/api/experiments", json=invalid)
        assert response.status_code == 422


def test_local_model_branch_saves_results(monkeypatch) -> None:
    def fake_samples(plan, model_name, sample_limit):
        return ([{
            "sample": 1,
            "topic": "cooking",
            "question": "Beginner guide to cooking",
            "answer": "A short local test answer.",
            "model": model_name,
            "provider": "ollama_local",
        }], [])

    monkeypatch.setattr(workflow, "run_local_model_samples", fake_samples)
    payload = {**SAMPLE, "run_local_model": True, "model_sample_limit": 1}
    with TestClient(app) as client:
        created = client.post("/api/experiments", json=payload)
        assert created.status_code == 201
        result = created.json()
        assert result["model_results"][0]["provider"] == "ollama_local"
        fetched = client.get(f"/api/experiments/{result['id']}").json()
        assert fetched["model_results"][0]["answer"] == "A short local test answer."

