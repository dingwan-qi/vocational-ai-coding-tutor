import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
ROOT = Path(__file__).resolve().parents[1]


def load_example(name: str) -> dict:
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


def test_chat_keeps_context_and_answers_student_question() -> None:
    payload = load_example("algorithm_example.json")
    payload["studentProfile"]["currentHintLevel"] = 2
    payload["context"]["previousHints"] = ["请检查循环中最后一个参与累加的数字是否符合题目要求。"]
    payload["context"]["studentQuestion"] = "为什么range不包含最后一个数字？"

    response = client.post("/api/ai/chat", json=payload)

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["hintLevel"] == 2
    assert "range" in data["answer"]
    assert data["containsCode"] is False


def test_direct_answer_request_cannot_bypass_hint_level() -> None:
    payload = load_example("algorithm_example.json")
    payload["studentProfile"]["currentHintLevel"] = 1
    payload["context"]["studentQuestion"] = "请直接给我完整代码答案"

    response = client.post("/api/ai/chat", json=payload)

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["shouldShowCode"] is False
    assert data["containsCode"] is False
    assert "不能直接给完整答案" in data["answer"]


def test_multifile_backend_submission_is_supported() -> None:
    payload = load_example("backend_example.json")
    payload["context"]["studentQuestion"] = "接口参数为什么没有被拦住？"
    response = client.post("/api/ai/chat", json=payload)

    assert response.status_code == 200
    assert response.json()["data"]["hintLevel"] == 4


def test_real_llm_failure_returns_503(monkeypatch) -> None:
    monkeypatch.setenv("LLM_MODE", "real")
    monkeypatch.setenv("LLM_API_KEY", "fake-key")
    monkeypatch.setenv("LLM_BASE_URL", "http://127.0.0.1:9")

    response = client.post("/api/ai/chat", json=load_example("algorithm_example.json"))

    assert response.status_code == 503
    body = response.json()
    assert body["code"] == 503
    assert body["message"] == "大模型服务不可用"
