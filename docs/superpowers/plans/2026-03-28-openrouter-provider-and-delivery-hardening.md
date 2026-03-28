# OpenRouter Provider And Delivery Hardening Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add OpenRouter as a configurable LLM provider, harden the mock logistics workflow into a closed loop, and make local startup, testing, and delivery validation reliable.

**Architecture:** Keep Google ADK as the orchestration framework and introduce a small model-provider configuration layer that selects either Gemini or OpenRouter at startup. Preserve the current agent hierarchy, but move model selection out of `agent.py`, make the mock API stateful enough to support create-query-track-delete workflows, and add focused tests that validate provider selection, workflow correctness, and documented startup behavior.

**Tech Stack:** Python 3.11, Google ADK 1.28, LiteLLM via `google-adk[extensions]`, OpenRouter, pytest, Chrome DevTools-based manual validation

---

## File Structure

- Modify: `requirements.txt`
  Add ADK extensions support needed for `LiteLlm`.
- Modify: `.env.example`
  Document both Gemini and OpenRouter configuration shapes.
- Modify: `.gitignore`
  Ignore generated ADK runtime artifacts.
- Create: `logistics_agent/config.py`
  Centralize provider selection, model construction, and environment validation.
- Modify: `logistics_agent/agent.py`
  Replace hard-coded Gemini model string with configured provider model.
- Modify: `logistics_agent/mock/api.py`
  Make order lifecycle stateful and align deletion/tracking behavior with workflow expectations.
- Modify: `logistics_agent/tools/order_tools.py`
  Add safe JSON parsing and structured tool-level validation failures.
- Modify: `README.md`
  Fix local startup command, describe provider options, and document acceptance steps.
- Modify: `deploy.sh`
  Remove surprising defaults and align deploy behavior with documented startup/deploy inputs.
- Create: `tests/test_config.py`
  Verify provider selection and required environment variables.
- Modify: `tests/test_mock_api.py`
  Add workflow closure tests for create-query-track-delete.
- Modify: `tests/test_order_tools.py`
  Add invalid `items_json` coverage.
- Create: `tests/test_readme_workflow.py`
  Add lightweight regression checks for the documented startup assumptions where practical.

### Task 1: Add Provider Configuration Layer

**Files:**
- Create: `logistics_agent/config.py`
- Modify: `logistics_agent/agent.py:1-110`
- Test: `tests/test_config.py`

- [ ] **Step 1: Write the failing provider selection tests**

```python
import os
import pytest

from logistics_agent.config import build_model, get_provider_name


def test_default_provider_is_gemini(monkeypatch):
    monkeypatch.delenv("LOGISTICS_AGENT_MODEL_PROVIDER", raising=False)
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key")
    assert get_provider_name() == "gemini"
    assert build_model() == "gemini-2.5-flash"


def test_openrouter_provider_requires_key(monkeypatch):
    monkeypatch.setenv("LOGISTICS_AGENT_MODEL_PROVIDER", "openrouter")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(ValueError, match="OPENROUTER_API_KEY"):
        build_model()
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `source .venv/bin/activate && pytest tests/test_config.py -v`
Expected: FAIL because `logistics_agent.config` does not exist.

- [ ] **Step 3: Write the minimal provider configuration implementation**

```python
import os


DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
DEFAULT_OPENROUTER_MODEL = "openrouter/openai/gpt-4.1-mini"


def get_provider_name() -> str:
    return os.getenv("LOGISTICS_AGENT_MODEL_PROVIDER", "gemini").strip().lower()


def build_model():
    provider = get_provider_name()
    if provider == "gemini":
        if not os.getenv("GOOGLE_API_KEY") and not os.getenv("GOOGLE_GENAI_USE_VERTEXAI"):
            raise ValueError("Gemini provider requires GOOGLE_API_KEY or Vertex AI configuration")
        return os.getenv("LOGISTICS_AGENT_GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
    if provider == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OpenRouter provider requires OPENROUTER_API_KEY")
        model_name = os.getenv("LOGISTICS_AGENT_OPENROUTER_MODEL", DEFAULT_OPENROUTER_MODEL)
        from google.adk.models.lite_llm import LiteLlm
        return LiteLlm(model=model_name, api_key=api_key)
    raise ValueError(f"Unsupported model provider: {provider}")
```

- [ ] **Step 4: Update agent construction to use the provider layer**

```python
from .config import build_model

MODEL = build_model()
```

- [ ] **Step 5: Run provider tests to verify they pass**

Run: `source .venv/bin/activate && pytest tests/test_config.py -v`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add logistics_agent/config.py logistics_agent/agent.py tests/test_config.py
git commit -m "feat: add configurable model provider support"
```

### Task 2: Install And Verify LiteLLM Extensions Support

**Files:**
- Modify: `requirements.txt`
- Test: `tests/test_config.py`

- [ ] **Step 1: Write the dependency change**

```txt
google-adk[extensions]>=1.0.0
pytest>=8.0.0
pytest-asyncio>=0.24.0
```

- [ ] **Step 2: Reinstall dependencies**

Run: `source .venv/bin/activate && pip install -r requirements.txt`
Expected: `google-adk[extensions]` and LiteLLM-related packages install successfully.

- [ ] **Step 3: Verify LiteLlm import works**

Run:

```bash
source .venv/bin/activate && python - <<'PY'
from google.adk.models.lite_llm import LiteLlm
print(LiteLlm.__name__)
PY
```

Expected: prints `LiteLlm`

- [ ] **Step 4: Re-run provider tests**

Run: `source .venv/bin/activate && pytest tests/test_config.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add requirements.txt
git commit -m "chore: install ADK extensions for non-Google providers"
```

### Task 3: Make Mock Order Workflow Stateful

**Files:**
- Modify: `logistics_agent/mock/api.py:1-276`
- Test: `tests/test_mock_api.py`

- [ ] **Step 1: Write failing lifecycle tests**

```python
from logistics_agent.mock.api import MockLogisticsAPI


def test_create_order_can_be_queried_tracked_and_deleted():
    created = MockLogisticsAPI.create_order(
        channel_id="HK_TNT",
        customer_number="FLOW-001",
        country_code="US",
        consignee_name="John Doe",
        consignee_address="123 Main St",
        consignee_city="Los Angeles",
        consignee_zipcode="90001",
        consignee_province="CA",
        pieces=1,
        weight=2.5,
        items=[],
    )
    waybill = created["data"][0]["waybillnumber"]

    queried = MockLogisticsAPI.query_orders(customer_number="FLOW-001")
    assert any(order["customernumber1"] == "FLOW-001" for order in queried["data"])

    tracked = MockLogisticsAPI.track_shipment(waybill_numbers=[waybill])
    assert tracked["data"][0]["status"] in {"created", "in_transit", "draft"}

    deleted = MockLogisticsAPI.delete_order(customer_number="FLOW-001")
    assert deleted["code"] == 0

    queried_after_delete = MockLogisticsAPI.query_orders(customer_number="FLOW-001")
    assert queried_after_delete["data"] == []
```

- [ ] **Step 2: Run the mock API test to verify it fails**

Run: `source .venv/bin/activate && pytest tests/test_mock_api.py::test_create_order_can_be_queried_tracked_and_deleted -v`
Expected: FAIL because created orders are not persisted.

- [ ] **Step 3: Implement minimal stateful storage changes**

```python
def _find_order(identifier: str):
    return next(
        (
            order for order in _MOCK_ORDERS
            if identifier in {
                order["customernumber1"],
                order["waybillnumber"],
                order["systemnumber"],
            }
        ),
        None,
    )


def create_order(...):
    ...
    new_order = {
        "systemnumber": sys_number,
        "waybillnumber": waybill,
        "customernumber1": customer_number,
        "channelid": channel_id,
        "countrycode": country_code,
        "consigneename": consignee_name,
        "consigneecity": consignee_city,
        "consigneeprovince": consignee_province,
        "status": "draft",
        "forecastweight": weight,
        "number": pieces,
        "createdate": now_string,
    }
    _MOCK_ORDERS.append(new_order)
    ...
```

- [ ] **Step 4: Enforce realistic delete rules**

```python
if match["status"] not in {"draft", "created"}:
    return {"code": -1, "msg": f"Order {identifier} cannot be deleted after pickup", "data": []}
_MOCK_ORDERS.remove(match)
```

- [ ] **Step 5: Extend tracking to newly created orders**

```python
tracks = _TRACKING_EVENTS.get(status) or [
    {"date": match["createdate"], "event": "Order created", "event_cn": "订单已创建", "location": "Shenzhen, CN"}
]
```

- [ ] **Step 6: Run the targeted mock API tests**

Run: `source .venv/bin/activate && pytest tests/test_mock_api.py -v`
Expected: PASS

- [ ] **Step 7: Commit**

```bash
git add logistics_agent/mock/api.py tests/test_mock_api.py
git commit -m "feat: make mock logistics workflow stateful"
```

### Task 4: Harden Tool-Level Validation

**Files:**
- Modify: `logistics_agent/tools/order_tools.py:1-104`
- Test: `tests/test_order_tools.py`

- [ ] **Step 1: Write the failing invalid JSON test**

```python
from logistics_agent.tools.order_tools import create_order


def test_create_order_rejects_invalid_items_json():
    result = create_order(
        channel_id="HK_TNT",
        customer_number="BAD-JSON-001",
        country_code="US",
        consignee_name="Test User",
        consignee_address="456 Test Ave",
        consignee_city="New York",
        consignee_zipcode="10001",
        consignee_province="NY",
        pieces=1,
        weight=1.5,
        items_json="{bad json}",
    )
    assert result["code"] == -1
    assert "items_json" in result["msg"]
```

- [ ] **Step 2: Run the targeted tool test to verify it fails**

Run: `source .venv/bin/activate && pytest tests/test_order_tools.py::test_create_order_rejects_invalid_items_json -v`
Expected: FAIL because `json.loads()` raises an exception.

- [ ] **Step 3: Implement minimal validation**

```python
try:
    items = json.loads(items_json) if items_json else None
except json.JSONDecodeError:
    return {"code": -1, "msg": "Invalid items_json: must be valid JSON array", "data": []}

if items is not None and not isinstance(items, list):
    return {"code": -1, "msg": "Invalid items_json: must decode to a list", "data": []}
```

- [ ] **Step 4: Run the order tool tests**

Run: `source .venv/bin/activate && pytest tests/test_order_tools.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add logistics_agent/tools/order_tools.py tests/test_order_tools.py
git commit -m "fix: validate order tool payload parsing"
```

### Task 5: Fix Local Startup And Delivery Documentation

**Files:**
- Modify: `README.md:1-114`
- Modify: `.env.example`
- Modify: `deploy.sh:1-38`
- Modify: `.gitignore`

- [ ] **Step 1: Write the documentation acceptance checklist into README**

```markdown
## Local Development

```bash
cp .env.example .env
source .venv/bin/activate
adk web .
```

Use `LOGISTICS_AGENT_MODEL_PROVIDER=gemini` for Gemini or
`LOGISTICS_AGENT_MODEL_PROVIDER=openrouter` for OpenRouter.
```
```

- [ ] **Step 2: Update `.env.example` with both provider shapes**

```env
# Provider selection
LOGISTICS_AGENT_MODEL_PROVIDER=gemini

# Gemini
GOOGLE_API_KEY=your-gemini-api-key-here
# LOGISTICS_AGENT_GEMINI_MODEL=gemini-2.5-flash

# OpenRouter
# LOGISTICS_AGENT_MODEL_PROVIDER=openrouter
# OPENROUTER_API_KEY=your-openrouter-api-key-here
# LOGISTICS_AGENT_OPENROUTER_MODEL=openrouter/openai/gpt-4.1-mini
```

- [ ] **Step 3: Remove surprising deployment defaults**

```bash
PROJECT_ID="${GOOGLE_CLOUD_PROJECT:?GOOGLE_CLOUD_PROJECT must be set}"
REGION="${GOOGLE_CLOUD_REGION:-us-central1}"
```

- [ ] **Step 4: Ignore generated runtime artifacts**

```gitignore
logistics_agent/.adk/
.adk/
```

- [ ] **Step 5: Review README for consistency**

Run: `rg -n "adk web|GOOGLE_API_KEY|OPENROUTER_API_KEY|openrouter|gemini" README.md .env.example deploy.sh`
Expected: provider setup and startup instructions are internally consistent.

- [ ] **Step 6: Commit**

```bash
git add README.md .env.example deploy.sh .gitignore
git commit -m "docs: fix startup and provider configuration guidance"
```

### Task 6: Add End-To-End Regression Coverage For Startup And Workflow

**Files:**
- Create: `tests/test_readme_workflow.py`
- Modify: `tests/test_mock_api.py`
- Modify: `tests/test_config.py`

- [ ] **Step 1: Write a failing startup regression test**

```python
from pathlib import Path


def test_readme_uses_repository_root_as_adk_web_target():
    readme = Path("README.md").read_text(encoding="utf-8")
    assert "adk web ." in readme
    assert "adk web ./logistics_agent" not in readme
```

- [ ] **Step 2: Run the startup regression test to verify it fails**

Run: `source .venv/bin/activate && pytest tests/test_readme_workflow.py -v`
Expected: FAIL until README is updated.

- [ ] **Step 3: Add a provider regression test for OpenRouter objects**

```python
def test_openrouter_provider_builds_litellm_model(monkeypatch):
    monkeypatch.setenv("LOGISTICS_AGENT_MODEL_PROVIDER", "openrouter")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    model = build_model()
    assert model.__class__.__name__ == "LiteLlm"
```

- [ ] **Step 4: Run the full test suite**

Run: `source .venv/bin/activate && pytest tests/ -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_readme_workflow.py tests/test_config.py tests/test_mock_api.py README.md
git commit -m "test: add startup and provider regression coverage"
```

### Task 7: Manual Acceptance Validation With OpenRouter

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Create a local `.env` for OpenRouter validation**

Run:

```bash
cat > .env <<'EOF'
LOGISTICS_AGENT_MODEL_PROVIDER=openrouter
OPENROUTER_API_KEY=YOUR_REAL_OPENROUTER_KEY
LOGISTICS_AGENT_OPENROUTER_MODEL=openrouter/openai/gpt-4.1-mini
EOF
```

Expected: `.env` exists locally and is ignored by git.

- [ ] **Step 2: Start the app exactly as documented**

Run: `source .venv/bin/activate && adk web . --host 127.0.0.1 --port 8000`
Expected: server starts and `/list-apps?relative_path=./` includes `logistics_agent`.

- [ ] **Step 3: Verify the app list is correct**

Run: `curl -s 'http://127.0.0.1:8000/list-apps?relative_path=./'`
Expected: output contains `logistics_agent`

- [ ] **Step 4: Validate a real natural-language query in the UI**

Manual browser flow:

1. Open `http://127.0.0.1:8000`
2. Select `logistics_agent`
3. Send `查询订单 DEMO-SZ-LA-001 的运输状态`
4. Confirm the agent returns shipment status instead of an auth/provider error

Expected: successful response with order/tracking details.

- [ ] **Step 5: Validate the create-order workflow**

Manual browser flow:

1. Send `创建一个从深圳到洛杉矶的新货运单，渠道用 HK_TNT，收件人 John Doe，地址 123 Main St，城市 Los Angeles，邮编 90001，州 CA，1 件，2.5kg，商品是 1 个 phone case，申报价 5.99 USD`
2. Capture the returned customer number or waybill
3. Send a follow-up query for the created order

Expected: the created order can be found in a follow-up query in the same session.

- [ ] **Step 6: Shut down the server and record results in README**

Run: `CTRL+C`
Expected: server exits cleanly

- [ ] **Step 7: Commit**

```bash
git add README.md
git commit -m "docs: record validated local acceptance workflow"
```

### Task 8: Final Delivery Gate

**Files:**
- Modify: `README.md` if needed

- [ ] **Step 1: Run the final automated gate**

Run:

```bash
source .venv/bin/activate && \
python -m compileall logistics_agent tests && \
pytest tests/ -q
```

Expected: compile step succeeds and all tests pass.

- [ ] **Step 2: Run the final startup gate**

Run:

```bash
source .venv/bin/activate && \
LOGISTICS_AGENT_MODEL_PROVIDER=openrouter \
OPENROUTER_API_KEY="$OPENROUTER_API_KEY" \
adk web . --host 127.0.0.1 --port 8000
```

Expected: app starts without import/provider errors.

- [ ] **Step 3: Complete the delivery checklist**

Checklist:

- README startup instructions are correct
- `.env.example` matches supported providers
- OpenRouter provider works with a real key
- Mock order lifecycle is closed-loop
- Full test suite passes
- No generated `.adk` artifacts are staged for commit

- [ ] **Step 4: Commit**

```bash
git status --short
git add README.md .env.example .gitignore requirements.txt logistics_agent tests deploy.sh
git commit -m "chore: prepare logistics agent for delivery"
```
