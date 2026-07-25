import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
ROOT = Path(__file__).resolve().parents[1]


def load_example(name: str) -> dict:
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


def assert_unified_response(body: dict, code: int = 200) -> None:
    assert body["code"] == code
    assert "message" in body
    assert "data" in body
    assert "timestamp" in body


def test_health_check_is_available() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert_unified_response(body)
    assert body["data"]["service"] == "ai-tutor-service"
    assert body["data"]["status"] == "UP"


def test_diagnose_returns_unified_format_for_single_source_code() -> None:
    payload = load_example("algorithm_example.json")
    response = client.post("/api/ai/diagnose", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert_unified_response(body)
    assert body["data"]["errorType"] == "LOOP_BOUNDARY_ERROR"
    assert "循环" in body["data"]["diagnosis"]


def test_different_task_types_use_different_analysis_focus() -> None:
    algorithm = client.post("/api/ai/diagnose", json=load_example("algorithm_example.json")).json()
    database = client.post("/api/ai/diagnose", json=load_example("database_example.json")).json()

    assert "边界" in algorithm["data"]["thinkingDirection"]
    assert "连接" in database["data"]["thinkingDirection"]


def test_different_student_levels_change_explanation_style() -> None:
    beginner_payload = load_example("algorithm_example.json")
    advanced_payload = load_example("algorithm_example.json")
    advanced_payload["studentProfile"]["level"] = "advanced"

    beginner = client.post("/api/ai/diagnose", json=beginner_payload).json()
    advanced = client.post("/api/ai/diagnose", json=advanced_payload).json()

    assert "一步一步" in beginner["data"]["learningSuggestion"]
    assert "可维护性" in advanced["data"]["learningSuggestion"]


def test_invalid_evaluation_status_is_rejected() -> None:
    payload = load_example("algorithm_example.json")
    payload["evaluationResult"]["evaluationStatus"] = "wrong_answer"

    response = client.post("/api/ai/diagnose", json=payload)

    assert response.status_code == 422
    assert_unified_response(response.json(), 422)


def test_invalid_task_type_is_rejected() -> None:
    payload = load_example("algorithm_example.json")
    payload["task"]["taskType"] = "coding"

    response = client.post("/api/ai/diagnose", json=payload)

    assert response.status_code == 422
    assert_unified_response(response.json(), 422)
