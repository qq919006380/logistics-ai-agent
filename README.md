# Logistics AI Agent

A multi-agent AI system for cross-border logistics operations, built with [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/).

The agent intelligently interacts with the T6 cross-border shipping system APIs to handle order management, shipment tracking, pricing estimation, and reference data queries.

## Architecture

```
                        User Request
                             |
                    [Root Coordinator Agent]
                     /    |     |      \
              Order   Tracking  Pricing  Reference
              Agent    Agent    Agent     Agent
                |        |       |         |
            Mock API Layer (simulated T6 responses)
```

**Why multi-agent?** Each domain (orders, tracking, pricing, reference data) has distinct tools and reasoning patterns. Separating them into specialized agents:
- Reduces hallucination by limiting each agent's tool scope
- Makes the system easier to test, extend, and maintain
- Lets the coordinator handle cross-domain workflows (e.g., "ship from Shenzhen to LA" triggers reference -> pricing -> order)

## Agent Capabilities

| Agent | What it does | Tools |
|-------|-------------|-------|
| **Order Agent** | Create, query, delete shipments | `create_order`, `query_orders`, `delete_order`, `get_waybill_number` |
| **Tracking Agent** | Track packages and delivery status | `track_shipment` |
| **Pricing Agent** | Estimate shipping costs | `estimate_shipping_cost` |
| **Reference Agent** | Look up channels, countries, currencies | `query_channels`, `query_destinations`, `query_currencies` |

## Example Interactions

- "Track shipment EV2145664012CN" -> Tracking Agent
- "How much to ship 5kg to the US via DHL?" -> Pricing Agent
- "Create a shipment from Shenzhen to Los Angeles" -> Coordinator orchestrates Reference + Pricing + Order
- "What shipping channels are available?" -> Reference Agent
- "Delete order DEMO-SZ-LA-001" -> Order Agent

## Setup

### Prerequisites

- Python 3.11+
- Google Cloud SDK (`gcloud`) configured for deployment
- A `GOOGLE_API_KEY` for Gemini, or an `OPENROUTER_API_KEY` for OpenRouter

### Local Development

```bash
# Clone and install
git clone <repo-url>
cd logistics-ai-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Set your API key(s)
export GOOGLE_API_KEY="your-key-here"
export OPENROUTER_API_KEY="your-openrouter-key-here"

# Choose the active provider in code
# logistics_agent/config.py -> ACTIVE_PROVIDER = "gemini"
# logistics_agent/config.py -> ACTIVE_PROVIDER = "openrouter"

# Run locally with ADK dev UI
adk web .

# Run tests
pytest tests/ -v
```

### Deploy to Google Cloud Run

```bash
# One-click deploy (requires gcloud auth + billing-enabled project)
./deploy.sh

# Or manually:
adk deploy cloud_run \
    --project=your-project-id \
    --region=us-central1 \
    --service_name=logistics-ai-agent \
    --with_ui \
    ./logistics_agent
```

## Design Decisions

1. **Mock API layer**: All T6 API calls go through `MockLogisticsAPI`. The mock returns realistic data matching the real API response format. To switch to the real API, replace `MockLogisticsAPI` methods with HTTP POST calls - zero changes needed in tools or agents.

2. **Tool docstrings as contracts**: Each tool function's docstring precisely describes when to use it and what parameters mean. The LLM uses these to decide tool selection and parameter extraction. This is why docstrings are detailed while code is minimal.

3. **Flat agent structure**: All 4 sub-agents sit directly under the coordinator (no nested hierarchies). This keeps routing simple and predictable for the LLM.

4. **String parameters for lists**: Tools accept comma-separated strings instead of `list[str]` because ADK's function-calling works more reliably with primitive types.

## Project Structure

```
logistics_agent/           # ADK agent package
├── __init__.py           # Package entry point
├── agent.py              # Agent definitions (coordinator + 4 sub-agents)
├── tools/                # Tool functions (one file per domain)
│   ├── order_tools.py
│   ├── tracking_tools.py
│   ├── pricing_tools.py
│   └── reference_tools.py
└── mock/                 # Mock API layer
    └── api.py            # MockLogisticsAPI with realistic T6 responses
tests/                    # Pytest test suite
deploy.sh                 # One-click Cloud Run deployment
```

## API Documentation

The agent is built against the [T6 Cross-Border Logistics API](http://47.115.60.18/api/doc), covering 27 endpoints across order management, tracking, pricing, and reference data.

## LLM Providers

The agent uses Google ADK for orchestration and supports two model providers.

Secrets live in `.env`. The active provider is selected in `logistics_agent/config.py` via `ACTIVE_PROVIDER`.
- `gemini` uses `GOOGLE_API_KEY`.
- `openrouter` uses `OPENROUTER_API_KEY` and ADK's LiteLLM connector.
