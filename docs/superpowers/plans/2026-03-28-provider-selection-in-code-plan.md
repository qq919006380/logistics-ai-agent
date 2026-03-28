# Provider Selection In Code Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move LLM provider selection fully into code so `.env` only stores `GOOGLE_API_KEY` and `OPENROUTER_API_KEY`, while preserving working Gemini and OpenRouter support.

**Architecture:** Keep `logistics_agent/config.py` as the single model-configuration boundary, but replace env-driven provider selection with an explicit `ACTIVE_PROVIDER` constant in code. Update docs and tests so secrets remain in environment variables, provider behavior remains in code, and the agent layer continues to consume only `build_model()`.

**Tech Stack:** Python 3.11, Google ADK 1.28, LiteLLM via `google-adk[extensions]`, pytest

---

## File Structure

- Modify: `logistics_agent/config.py`
  Replace env-based provider switching with a code-level `ACTIVE_PROVIDER` constant and explicit provider builders.
- Modify: `tests/test_config.py`
  Rewrite tests around `ACTIVE_PROVIDER` behavior and explicit error messages.
- Modify: `README.md`
  Remove env-driven provider switching docs and explain that provider selection happens in `config.py`.
- Modify: `.env.example`
  Reduce to `GOOGLE_API_KEY` and `OPENROUTER_API_KEY` only.
- Modify: `tests/test_readme_workflow.py`
  Update docs regression checks to match the new architecture.

### Task 1: Refactor Provider Selection To A Code Constant

**Files:**
- Modify: `logistics_agent/config.py`
- Test: `tests/test_config.py`

- [ ] **Step 1: Write the failing tests for code-level provider selection**

```python
import importlib
import pytest

import logistics_agent.config as config


def test_build_model_uses_active_provider_gemini(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key")
    monkeypatch.setattr(config, "ACTIVE_PROVIDER", "gemini")
    assert config.build_model() == "gemini-2.5-flash"


def test_build_model_requires_google_key_for_gemini(monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.setattr(config, "ACTIVE_PROVIDER", "gemini")
    with pytest.raises(ValueError, match="Gemini provider requires GOOGLE_API_KEY"):
        config.build_model()


def test_build_model_requires_openrouter_key(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(config, "ACTIVE_PROVIDER", "openrouter")
    with pytest.raises(ValueError, match="OpenRouter provider requires OPENROUTER_API_KEY"):
        config.build_model()


def test_build_model_rejects_unsupported_provider(monkeypatch):
    monkeypatch.setattr(config, "ACTIVE_PROVIDER", "invalid")
    with pytest.raises(ValueError, match="Unsupported model provider: invalid"):
        config.build_model()
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `source .venv/bin/activate && pytest tests/test_config.py -v`
Expected: FAIL because current config still reads provider choice from environment variables and does not enforce the new exact messages.

- [ ] **Step 3: Rewrite `config.py` around `ACTIVE_PROVIDER`**

```python
ACTIVE_PROVIDER = "gemini"
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
DEFAULT_OPENROUTER_MODEL = "openrouter/openai/gpt-4.1-mini"


def _build_gemini_model() -> str:
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("Gemini provider requires GOOGLE_API_KEY")
    return DEFAULT_GEMINI_MODEL


def _build_openrouter_model():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OpenRouter provider requires OPENROUTER_API_KEY")
    try:
        from google.adk.models.lite_llm import LiteLlm
    except ImportError as exc:
        raise RuntimeError(
            "OpenRouter provider requires google-adk[extensions] to be installed"
        ) from exc
    return LiteLlm(model=DEFAULT_OPENROUTER_MODEL, api_key=api_key)


def build_model():
    if ACTIVE_PROVIDER == "gemini":
        return _build_gemini_model()
    if ACTIVE_PROVIDER == "openrouter":
        return _build_openrouter_model()
    raise ValueError(f"Unsupported model provider: {ACTIVE_PROVIDER}")
```

- [ ] **Step 4: Decide what to do with `get_provider_name()`**

Pick one and apply it consistently:

- Remove `get_provider_name()` entirely if no callers need it.
- Or keep it as:

```python
def get_provider_name() -> str:
    return ACTIVE_PROVIDER
```

If kept, update tests to treat it as a thin helper only.

- [ ] **Step 5: Run the provider tests**

Run: `source .venv/bin/activate && pytest tests/test_config.py -v`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add logistics_agent/config.py tests/test_config.py
git commit -m "refactor: move provider selection into code"
```

### Task 2: Simplify Environment Variable Documentation

**Files:**
- Modify: `.env.example`
- Modify: `README.md`
- Test: `tests/test_readme_workflow.py`

- [ ] **Step 1: Write the failing docs regression tests**

```python
from pathlib import Path


def test_env_example_only_documents_api_keys():
    env_example = Path(".env.example").read_text(encoding="utf-8")
    assert "GOOGLE_API_KEY" in env_example
    assert "OPENROUTER_API_KEY" in env_example
    assert "LOGISTICS_AGENT_MODEL_PROVIDER" not in env_example
    assert "LOGISTICS_AGENT_GEMINI_MODEL" not in env_example
    assert "LOGISTICS_AGENT_OPENROUTER_MODEL" not in env_example
    assert "VERTEX" not in env_example.upper()


def test_readme_says_provider_switch_happens_in_code():
    readme = Path("README.md").read_text(encoding="utf-8")
    assert "logistics_agent/config.py" in readme
    assert "LOGISTICS_AGENT_MODEL_PROVIDER" not in readme
    assert "LOGISTICS_AGENT_GEMINI_MODEL" not in readme
    assert "LOGISTICS_AGENT_OPENROUTER_MODEL" not in readme
    assert "VERTEX" not in readme.upper()
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `source .venv/bin/activate && pytest tests/test_readme_workflow.py -v`
Expected: FAIL because current docs still mention env-driven provider selection.

- [ ] **Step 3: Reduce `.env.example` to secrets only**

```env
GOOGLE_API_KEY=your-gemini-api-key-here
# OPENROUTER_API_KEY=your-openrouter-api-key-here
```

- [ ] **Step 4: Rewrite README provider setup guidance**

Update README so it says:

- Put API keys in `.env`
- Switch active provider in `logistics_agent/config.py`
- Run `adk web .`

Example text to add:

```markdown
The app reads provider secrets from `.env`, but the active provider is selected in `logistics_agent/config.py` via `ACTIVE_PROVIDER`.
```

- [ ] **Step 5: Run the docs regression tests**

Run: `source .venv/bin/activate && pytest tests/test_readme_workflow.py -v`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add .env.example README.md tests/test_readme_workflow.py
git commit -m "docs: move provider switching guidance into code"
```

### Task 3: Remove Env-Driven Provider Assumptions From Tests

**Files:**
- Modify: `tests/test_config.py`
- Modify: `tests/test_readme_workflow.py`

- [ ] **Step 1: Search for stale env-driven assumptions**

Run: `rg -n "LOGISTICS_AGENT_MODEL_PROVIDER|LOGISTICS_AGENT_GEMINI_MODEL|LOGISTICS_AGENT_OPENROUTER_MODEL|Vertex|VERTEX" tests README.md .env.example logistics_agent`
Expected: find remaining references that must be removed or rewritten.

- [ ] **Step 2: Update any remaining tests to assert code-driven behavior**

Examples:

```python
def test_get_provider_name_reflects_active_provider(monkeypatch):
    monkeypatch.setattr(config, "ACTIVE_PROVIDER", "openrouter")
    assert config.get_provider_name() == "openrouter"
```

or remove the test entirely if `get_provider_name()` is removed.

- [ ] **Step 3: Run the focused regression suite**

Run:

```bash
source .venv/bin/activate && \
pytest tests/test_config.py tests/test_readme_workflow.py -q
```

Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add tests/test_config.py tests/test_readme_workflow.py README.md .env.example logistics_agent/config.py
git commit -m "test: align provider tests with code-level selection"
```

### Task 4: Run Full Regression Suite

**Files:**
- Modify: any touched files only if regressions are found

- [ ] **Step 1: Run syntax and test gates**

Run:

```bash
source .venv/bin/activate && \
python -m compileall logistics_agent tests && \
pytest tests/ -q
```

Expected: compile succeeds and all tests pass.

- [ ] **Step 2: If failures appear, fix only the minimal affected files**

Examples of acceptable fixes:

- `tests/test_config.py` if exact error messages differ
- `README.md` if wording misses the docs assertions
- `logistics_agent/config.py` if provider builders still rely on env strategy

- [ ] **Step 3: Re-run full regression suite**

Run:

```bash
source .venv/bin/activate && \
python -m compileall logistics_agent tests && \
pytest tests/ -q
```

Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add logistics_agent/config.py tests/test_config.py tests/test_readme_workflow.py README.md .env.example
git commit -m "chore: finalize code-driven provider selection"
```

### Task 5: Manual Acceptance Validation

**Files:**
- No code changes required unless defects are found

- [ ] **Step 1: Set `.env` with secrets only**

Expected `.env` shape:

```env
GOOGLE_API_KEY=...
OPENROUTER_API_KEY=...
```

No provider-selection variables should be required.

- [ ] **Step 2: Choose the active provider in code**

Edit `logistics_agent/config.py` so:

```python
ACTIVE_PROVIDER = "gemini"
```

or

```python
ACTIVE_PROVIDER = "openrouter"
```

- [ ] **Step 3: Start the app**

Run: `source .venv/bin/activate && adk web . --host 127.0.0.1 --port 8000`
Expected: server starts without configuration errors.

- [ ] **Step 4: Validate one real query**

Manual flow:

1. Open `http://127.0.0.1:8000`
2. Select `logistics_agent`
3. Send `查询订单 DEMO-SZ-LA-001 的运输状态`

Expected: returns a tracking response instead of a config/provider error.

- [ ] **Step 5: Validate provider switching by code**

Manual flow:

1. Stop server
2. Change `ACTIVE_PROVIDER` in `logistics_agent/config.py`
3. Restart with the same `.env`
4. Send the same query again

Expected: both providers work without changing `.env` structure.

- [ ] **Step 6: Commit only if code changed during defect fixes**

```bash
git status --short
```

If no code changed during acceptance, do not create an extra commit.
