import pytest

from logistics_agent.config import build_model


def test_default_provider_is_gemini(monkeypatch):
    monkeypatch.setattr("logistics_agent.config.ACTIVE_PROVIDER", "gemini")
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key")

    assert build_model() == "gemini-2.5-flash"


def test_gemini_provider_requires_key(monkeypatch):
    monkeypatch.setattr("logistics_agent.config.ACTIVE_PROVIDER", "gemini")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    with pytest.raises(ValueError, match="Gemini provider requires GOOGLE_API_KEY"):
        build_model()


def test_openrouter_provider_requires_key(monkeypatch):
    monkeypatch.setattr("logistics_agent.config.ACTIVE_PROVIDER", "openrouter")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    with pytest.raises(ValueError, match="OPENROUTER_API_KEY"):
        build_model()


def test_openrouter_provider_builds_litellm_object(monkeypatch):
    monkeypatch.setattr("logistics_agent.config.ACTIVE_PROVIDER", "openrouter")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    model = build_model()

    assert model.__class__.__name__ == "LiteLlm"


def test_unsupported_provider_raises(monkeypatch):
    monkeypatch.setattr("logistics_agent.config.ACTIVE_PROVIDER", "invalid")

    with pytest.raises(ValueError, match="Unsupported model provider: invalid"):
        build_model()
