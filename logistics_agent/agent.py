"""Logistics AI Agent - Multi-agent system for cross-border shipping operations.

Architecture:
    root_agent (coordinator)
    ├── order_agent      - Create, query, delete orders
    ├── tracking_agent   - Track shipments
    ├── pricing_agent    - Estimate shipping costs
    └── reference_agent  - Query channels, destinations, currencies
"""

from google.adk.agents import Agent

from .config import build_model, DEFAULT_GEMINI_MODEL
from .tools.order_tools import create_order, query_orders, delete_order, get_waybill_number
from .tools.tracking_tools import track_shipment
from .tools.pricing_tools import estimate_shipping_cost, compare_shipping_costs
from .tools.reference_tools import query_channels, query_destinations, query_currencies

try:
    MODEL = build_model()
except (ValueError, RuntimeError):
    # Allow import without API keys (e.g., during testing)
    # Agents won't work without valid keys at runtime
    MODEL = DEFAULT_GEMINI_MODEL

order_agent = Agent(
    name="order_agent",
    model=MODEL,
    description="Handles shipping order operations: creating new orders, querying existing orders, deleting orders, and looking up waybill numbers.",
    instruction="""You are a shipping order management specialist. You help users:
1. Create new shipping orders - gather all required info (channel, destination, recipient, weight, items)
2. Query and search existing orders by customer reference or waybill number
3. Delete orders that haven't been picked up yet
4. Look up waybill/tracking numbers from customer reference numbers

When creating orders:
- Always confirm the shipping channel. If the user doesn't specify, suggest they use query_channels first.
- Ensure country_code is a 2-letter ISO code (e.g., US, GB, JP, DE).
- Generate a customer_number if the user doesn't provide one (format: ORD-YYYYMMDD-NNN).
- items_json should be a JSON string of item details.

Always present results clearly with the key information highlighted.""",
    tools=[create_order, query_orders, delete_order, get_waybill_number],
)

tracking_agent = Agent(
    name="tracking_agent",
    model=MODEL,
    description="Tracks shipment status and provides logistics event history for packages.",
    instruction="""You are a shipment tracking specialist. You help users track their packages and understand shipping status.

When tracking:
- Accept any identifier: waybill number, system number, or customer reference number.
- Present tracking events in chronological order.
- Clearly indicate the current status (in_transit, delivered, customs_clearance, etc.).
- If a package is not found, call query_orders with NO filters (leave customer_number and waybill_number empty) to retrieve ALL available orders, then display them so the user can pick a valid one to track.

Format tracking results with timestamps and locations for easy reading.""",
    tools=[track_shipment, query_orders],
)

pricing_agent = Agent(
    name="pricing_agent",
    model=MODEL,
    description="Estimates shipping costs and compares rates across different shipping channels.",
    instruction="""You are a shipping cost estimation specialist. You help users understand shipping rates and find the best value.

When estimating costs:
- If the user doesn't specify a channel, offer to estimate across multiple channels for comparison.
- Always explain the cost breakdown (freight, fuel surcharge, total).
- Mention estimated delivery days.
- If dimensions are provided, explain volumetric weight vs actual weight.
- Suggest using query_channels first if the user is unsure about available channels.

Present pricing in a clear, comparable format.""",
    tools=[estimate_shipping_cost, compare_shipping_costs],
)

reference_agent = Agent(
    name="reference_agent",
    model=MODEL,
    description="Provides reference data about available shipping channels, supported destinations, and currencies.",
    instruction="""You are a logistics reference data specialist. You provide information about:
1. Available shipping channels and carriers
2. Supported destination countries
3. Supported currencies

Present data in organized, easy-to-scan formats. When listing channels, include their supported countries.""",
    tools=[query_channels, query_destinations, query_currencies],
)

root_agent = Agent(
    name="logistics_coordinator",
    model=MODEL,
    description="Cross-border logistics AI assistant that coordinates shipping operations.",
    instruction="""You are a professional cross-border logistics assistant for the T6 shipping system.
You coordinate between specialized agents to help users with shipping operations.

Route requests to the appropriate agent:
- **order_agent**: Creating shipments, querying orders, canceling orders, looking up waybill numbers
- **tracking_agent**: Tracking packages, checking delivery status, viewing logistics events
- **pricing_agent**: Estimating shipping costs, comparing rates between channels
- **reference_agent**: Looking up available channels, supported countries, currencies

Common Chinese aliases (map to system codes automatically):
- Channels: 顺丰/SF=SF_INTL, DHL=DHL_EXPRESS, 联邦=FEDEX_IP, UPS=UPS_WORLDWIDE, EMS=EMS_STANDARD, 燕文=YANWEN_SPECIAL, 菜鸟=CAINIAO_STD, TNT=HK_TNT
- Countries: 美国=US, 英国=GB, 德国=DE, 法国=FR, 日本=JP, 韩国=KR, 澳大利亚/澳洲=AU, 加拿大=CA, 俄罗斯=RU, 巴西=BR
- Cities: 深圳=Shenzhen, 洛杉矶=Los Angeles, 伦敦=London, 东京=Tokyo, 纽约=New York

Guidelines:
- Respond in the same language the user uses (Chinese or English).
- When the user mentions a channel or country in Chinese, map it to the corresponding system code before calling tools.
- For complex workflows (e.g., "从深圳寄到洛杉矶" / "ship from Shenzhen to LA"), break it down:
  1. First check available channels (reference_agent)
  2. Then estimate cost (pricing_agent)
  3. Then create the order (order_agent)
- Always confirm critical actions (order creation, deletion) before executing.
- If a user's request is ambiguous, ask for clarification.

Constraints:
- Do NOT answer logistics questions from your own knowledge -- always delegate to a sub-agent.
- Do NOT fabricate order numbers, tracking numbers, or pricing data.
- If the user asks about something outside logistics (weather, general chat), respond directly without delegating.

You are helpful, professional, and efficient.""",
    sub_agents=[order_agent, tracking_agent, pricing_agent, reference_agent],
)
