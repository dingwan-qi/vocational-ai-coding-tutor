import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
ROOT = Path(__file__).resolve().parents[1]


def load_example(name: str) -> dict:
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


def hint_for_level(level: int) -> dict:
    payload = load_example("algorithm_example.json")
    payload["studentProfile"]["currentHintLevel"] = level
    return client.post("/api/ai/hint", json=payload).json()["data"]


def test_hint_uses_unified_nested_request_structure() -> None:
    payload = load_example("algorithm_example.json")
    response = client.post("/api/ai/hint", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["code"] == 200
    assert body["data"]["hintLevel"] == 1
    assert body["data"]["relatedKnowledgePoints"]


def test_first_three_hint_levels_do_not_show_complete_code() -> None:
    for level in (1, 2, 3):
        data = hint_for_level(level)
        assert data["hintLevel"] == level
        assert data["shouldShowCode"] is False
        assert "referenceCode" not in data
        assert "codeFragment" not in data


def test_fourth_hint_level_only_returns_local_fragment() -> None:
    data = hint_for_level(4)

    assert data["shouldShowCode"] is False
    assert data["codeFragment"] == "range(1, n + 1)"
    assert "referenceCode" not in data


def test_fifth_hint_level_can_show_reference_code() -> None:
    data = hint_for_level(5)

    assert data["shouldShowCode"] is True
    assert "referenceCode" in data
    assert "range(1, n + 1)" in data["referenceCode"]


def test_multifile_frontend_submission_is_supported() -> None:
    response = client.post("/api/ai/hint", json=load_example("frontend_example.json"))

    assert response.status_code == 200
    body = response.json()
    assert body["data"]["hintLevel"] == 3
    assert "HTML" in body["data"]["hint"] or "第" in body["data"]["hint"]


def test_empty_submission_is_rejected() -> None:
    payload = load_example("algorithm_example.json")
    payload["submission"].pop("sourceCode", None)
    payload["submission"]["files"] = []

    response = client.post("/api/ai/hint", json=payload)

    assert response.status_code == 422
    assert response.json()["code"] == 422
