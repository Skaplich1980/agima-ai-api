from core.config import Settings


def test_starts_without_keys(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("ORCAROUTER_API_KEY", raising=False)
    s = Settings(_env_file=None)
    assert s.llm_available is False
    assert s.routers_config == []


def test_placeholder_key_ignored(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-v1-REPLACE_ME")
    s = Settings(_env_file=None)
    assert s.openrouter_api_key == ""


def test_router_order_openrouter_first(settings):
    routers = settings.routers_config
    assert [r["name"] for r in routers] == ["openrouter", "orcarouter"]
    assert [r["priority"] for r in routers] == [0, 1]


def test_priority_keywords_parsing(settings):
    assert settings.priority_keywords == ["qwen3", "deepseek-v3", "qwen-2.5-72b"]
