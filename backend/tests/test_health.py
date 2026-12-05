from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app


def test_settings_read_credentials_and_models_from_environment(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-secret")
    monkeypatch.setenv("OPENAI_CHAT_MODEL", "chat-test-model")
    monkeypatch.setenv("OPENAI_EMBEDDING_MODEL", "embedding-test-model")

    settings = Settings.from_environment()

    assert settings.openai_api_key == "test-secret"
    assert settings.openai_chat_model == "chat-test-model"
    assert settings.openai_embedding_model == "embedding-test-model"


def test_settings_use_configurable_model_defaults_without_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_CHAT_MODEL", raising=False)
    monkeypatch.delenv("OPENAI_EMBEDDING_MODEL", raising=False)

    settings = Settings.from_environment()

    assert settings.openai_api_key is None
    assert settings.openai_chat_model == "gpt-4.1-mini"
    assert settings.openai_embedding_model == "text-embedding-3-small"


def test_health_endpoint_returns_success_without_openai_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    response = TestClient(app).get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
