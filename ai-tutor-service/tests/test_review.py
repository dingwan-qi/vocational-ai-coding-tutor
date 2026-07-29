import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
ROOT = Path(__file__).resolve().parents[1]


def load_example(name: str) -> dict:
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


def test_no_api_key_uses_mock_mode() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["data"]["llmMode"] == "mock"


def test_review_returns_complete_structure() -> None:
    payload = load_example("algorithm_example.json")
    payload["submission"]["sourceCode"] = "n = int(input())\ntotal = 0\nfor i in range(1, n + 1):\n    total += i\nprint(total)"
    payload["evaluationResult"]["evaluationStatus"] = "ACCEPTED"
    payload["evaluationResult"]["score"] = 100
    payload["studentProfile"]["hintCount"] = 2
    payload["context"]["initialSourceCode"] = "n = int(input())\nsum = 0\nfor i in range(1, n):\n    sum += i\nprint(sum)"
    payload["context"]["completedAfterHintLevel"] = 2

    response = client.post("/api/ai/review", json=payload)

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["summary"]
    assert "masteredKnowledgePoints" in data
    assert "weakKnowledgePoints" in data
    assert data["hintCount"] == 2
    assert data["completedAfterHintLevel"] == 2
    assert data["independentCompletion"] is False


def test_project_example_can_call_review() -> None:
    response = client.post("/api/ai/review", json=load_example("project_example.json"))

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["recommendedTaskType"] == "project"
    assert data["weakKnowledgePoints"]
