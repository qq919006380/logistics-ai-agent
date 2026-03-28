from pathlib import Path

_PROJECT_ROOT = Path(__file__).parent.parent


def test_readme_uses_repository_root_as_adk_web_target():
    readme = (_PROJECT_ROOT / "README.md").read_text(encoding="utf-8")

    assert "adk web ." in readme
    assert "adk web ./logistics_agent" not in readme


def test_readme_moves_provider_switching_into_code():
    readme = (_PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    env_example = (_PROJECT_ROOT / ".env.example").read_text(encoding="utf-8")

    assert "logistics_agent/config.py" in readme
    assert "ACTIVE_PROVIDER" in readme
    assert "LOGISTICS_AGENT_MODEL_PROVIDER" not in readme
    assert "LOGISTICS_AGENT_GEMINI_MODEL" not in readme
    assert "LOGISTICS_AGENT_OPENROUTER_MODEL" not in readme
    assert "VERTEX" not in readme.upper()
    assert "LOGISTICS_AGENT_MODEL_PROVIDER" not in env_example
    assert "LOGISTICS_AGENT_GEMINI_MODEL" not in env_example
    assert "LOGISTICS_AGENT_OPENROUTER_MODEL" not in env_example
    assert "VERTEX" not in env_example.upper()
    assert "OPENROUTER_API_KEY" in readme
