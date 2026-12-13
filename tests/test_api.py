from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from app.main import create_app
from core.config import Settings
from core.llm_client import LLMResult


def _client(tmp_path, monkeypatch) -> TestClient:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("ORCAROUTER_API_KEY", raising=False)
    settings = Settings(_env_file=None)
    return TestClient(create_app(settings=settings, log_dir=tmp_path / "logs"))


def test_health_without_keys(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["llm_configured"] is False


def test_analyze_validation_422(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    assert client.post("/api/analyze", json={"text": ""}).status_code == 422


def test_analyze_success(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    client.app.state.llm.chat = AsyncMock(return_value=LLMResult(
        success=True, data={"summary": "s", "keywords": ["k"]}, model="m",
    ))
    resp = client.post("/api/analyze", json={"text": "hello"})
    assert resp.status_code == 200
    assert resp.json()["summary"] == "s"
    assert resp.json()["model"] == "m"


def test_analyze_llm_down_503(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    client.app.state.llm.chat = AsyncMock(return_value=LLMResult(
        success=False, error_message="all routers down",
    ))
    resp = client.post("/api/analyze", json={"text": "hello"})
    assert resp.status_code == 503


def test_analyze_bad_llm_shape_502(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    client.app.state.llm.chat = AsyncMock(return_value=LLMResult(
        success=True, data={"wrong": "shape"}, model="m",
    ))
    resp = client.post("/api/analyze", json={"text": "hello"})
    assert resp.status_code == 502
