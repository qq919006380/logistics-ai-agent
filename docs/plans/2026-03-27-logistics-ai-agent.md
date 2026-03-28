# Logistics AI Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a multi-agent logistics system using Google ADK that intelligently interacts with cross-border shipping APIs (T6 System), deployed to Google Cloud Run with one-click.

**Architecture:** A coordinator (root) agent routes user requests to 4 specialized sub-agents: OrderAgent (create/query/delete shipments), TrackingAgent (track packages), PricingAgent (freight estimation), and ReferenceAgent (channels, destinations, currencies). All API calls go through a mock layer that returns realistic responses based on the real API documentation.

**Tech Stack:** Python 3.11+, google-adk, Google Cloud Run, Gemini 2.5 Flash, pytest

---

## File Structure

```
logistics-ai-agent/
├── logistics_agent/           # ADK agent package
│   ├── __init__.py           # ADK entry: from . import agent
│   ├── agent.py              # root_agent (coordinator) + sub-agents
│   ├── tools/
│   │   ├── __init__.py       # re-export all tool functions
│   │   ├── order_tools.py    # create_order, query_orders, delete_order, get_waybill
│   │   ├── tracking_tools.py # track_shipment
│   │   ├── pricing_tools.py  # estimate_shipping_cost, query_price
│   │   └── reference_tools.py# query_channels, query_destinations, query_currencies
│   └── mock/
│       ├── __init__.py
│       └── api.py            # MockLogisticsAPI - simulates all T6 API responses
├── tests/
│   ├── __init__.py
│   ├── test_mock_api.py
│   ├── test_order_tools.py
│   ├── test_tracking_tools.py
│   ├── test_pricing_tools.py
│   └── test_reference_tools.py
├── requirements.txt
├── .env.example
├── deploy.sh                 # one-click deploy to Cloud Run
└── README.md
```

**Key design decisions:**
- `agent.py` defines ALL agents (root + sub-agents) in one file since each sub-agent is small (~10 lines). This avoids unnecessary module splitting.
- `tools/` separates tool functions by domain. Each file contains pure functions that can be independently tested.
- `mock/api.py` is a single MockLogisticsAPI class with static methods. This makes it trivial to swap for real HTTP calls later (just replace the mock class with a real API client).
- ADK's `--with_ui` flag provides a built-in web UI on Cloud Run, no need for a separate frontend.

---

## Task 1: Project Scaffolding & Dependencies

**Files:**
- Create: `requirements.txt`
- Create: `.env.example`
- Create: `.gitignore`
- Create: `logistics_agent/__init__.py`
- Create: `logistics_agent/tools/__init__.py`
- Create: `logistics_agent/mock/__init__.py`
- Create: `tests/__init__.py`

- [ ] **Step 1: Initialize git repo**

```bash
cd /Users/baichaowei/work/logistics-ai-agent
git init
```

- [ ] **Step 2: Create requirements.txt**

```txt
google-adk>=1.0.0
pytest>=8.0.0
pytest-asyncio>=0.24.0
```

- [ ] **Step 3: Create .env.example**

```env
# Option A: Use Google AI Studio API key (free)
GOOGLE_API_KEY=your-gemini-api-key-here

# Option B: Use Vertex AI (requires GCP project with billing)
# GOOGLE_CLOUD_PROJECT=your-project-id
# GOOGLE_CLOUD_LOCATION=us-central1
# GOOGLE_GENAI_USE_VERTEXAI=True
```

- [ ] **Step 4: Create .gitignore**

```gitignore
__pycache__/
*.pyc
.env
.venv/
*.egg-info/
dist/
build/
.pytest_cache/
```

- [ ] **Step 5: Create package __init__.py files**

`logistics_agent/__init__.py`:
```python
from . import agent
```

`logistics_agent/tools/__init__.py`:
```python
from .order_tools import create_order, query_orders, delete_order, get_waybill_number
from .tracking_tools import track_shipment
from .pricing_tools import estimate_shipping_cost
from .reference_tools import query_channels, query_destinations, query_currencies
```

`logistics_agent/mock/__init__.py`:
```python
from .api import MockLogisticsAPI
```

`tests/__init__.py`: empty file

- [ ] **Step 6: Install dependencies**

```bash
cd /Users/baichaowei/work/logistics-ai-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

- [ ] **Step 7: Commit**

```bash
git add requirements.txt .env.example .gitignore logistics_agent/__init__.py logistics_agent/tools/__init__.py logistics_agent/mock/__init__.py tests/__init__.py
git commit -m "chore: scaffold project structure and dependencies"
```

---

## Task 2: Mock API Layer

**Files:**
- Create: `logistics_agent/mock/api.py`
- Create: `tests/test_mock_api.py`

This is the foundation - all tools call this layer. Must be built and tested first.

- [ ] **Step 1: Write failing tests for MockLogisticsAPI**

`tests/test_mock_api.py`:
```python
import pytest
from logistics_agent.mock.api import MockLogisticsAPI


class TestMockCreateOrder:
    def test_create_order_success(self):
        result = MockLogisticsAPI.create_order(
            channel_id="HK_TNT",
            customer_number="TEST-001",
            country_code="US",
            consignee_name="John Doe",
            consignee_address="123 Main St",
            consignee_city="Los Angeles",
            consignee_zipcode="90001",
            consignee_province="CA",
            pieces=1,
            weight=2.5,
            items=[{
                "sku": "SKU-001",
                "cn_name": "手机壳",
                "en_name": "Phone Case",
                "quantity": 10,
                "price": 5.99,
                "currency": "USD",
                "weight": 0.25,
            }],
        )
        assert result["code"] == 0
        assert result["data"][0]["code"] == 0
        assert result["data"][0]["customernumber"] == "TEST-001"
        assert result["data"][0]["waybillnumber"]  # non-empty
        assert result["data"][0]["systemnumber"]  # non-empty

    def test_create_order_missing_required_field(self):
        result = MockLogisticsAPI.create_order(
            channel_id="HK_TNT",
            customer_number="TEST-002",
            country_code="",  # empty required field
            consignee_name="John Doe",
            consignee_address="123 Main St",
            consignee_city="Los Angeles",
            consignee_zipcode="90001",
            consignee_province="CA",
            pieces=1,
            weight=2.5,
        )
        assert result["code"] != 0


class TestMockQueryOrders:
    def test_query_orders_returns_paginated(self):
        result = MockLogisticsAPI.query_orders(page=1, limit=10)
        assert result["code"] == 0
        assert "data" in result
        assert len(result["data"]) <= 10

    def test_query_orders_by_customer_number(self):
        result = MockLogisticsAPI.query_orders(
            page=1, limit=10, customer_number="TEST-001"
        )
        assert result["code"] == 0


class TestMockDeleteOrder:
    def test_delete_order_success(self):
        result = MockLogisticsAPI.delete_order(customer_number="TEST-001")
        assert result["code"] == 0

    def test_delete_order_not_found(self):
        result = MockLogisticsAPI.delete_order(customer_number="NONEXIST-999")
        assert result["code"] != 0


class TestMockTrack:
    def test_track_by_waybill(self):
        result = MockLogisticsAPI.track_shipment(
            waybill_numbers=["EV2145664012CN"]
        )
        assert result["code"] == 0
        assert len(result["data"]) > 0
        assert "tracks" in result["data"][0]


class TestMockPricing:
    def test_estimate_shipping_cost(self):
        result = MockLogisticsAPI.estimate_shipping_cost(
            channel_id="HK_TNT",
            country_code="US",
            weight=2.5,
            pieces=1,
        )
        assert result["code"] == 0
        assert "data" in result


class TestMockReference:
    def test_query_channels(self):
        result = MockLogisticsAPI.query_channels()
        assert result["code"] == 0
        assert len(result["data"]) > 0

    def test_query_destinations(self):
        result = MockLogisticsAPI.query_destinations()
        assert result["code"] == 0

    def test_query_currencies(self):
        result = MockLogisticsAPI.query_currencies()
        assert result["code"] == 0
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /Users/baichaowei/work/logistics-ai-agent
source .venv/bin/activate
pytest tests/test_mock_api.py -v
```
Expected: FAIL - `ModuleNotFoundError: No module named 'logistics_agent.mock.api'`

- [ ] **Step 3: Implement MockLogisticsAPI**

`logistics_agent/mock/api.py`:
```python
"""Mock logistics API layer simulating the T6 cross-border shipping system.

All methods are static and return dicts matching the real API response format:
{"code": 0, "msg": "success", "data": [...]}

To switch to real API calls, replace this class with an HTTP client that
sends POST requests to the T6 endpoints with the same parameter signatures.
"""

import random
import string
from datetime import datetime, timedelta
from typing import Optional


def _random_id(prefix: str = "", length: int = 13) -> str:
    digits = "".join(random.choices(string.digits, k=length))
    return f"{prefix}{digits}"


def _waybill_number() -> str:
    letters = "".join(random.choices(string.ascii_uppercase, k=2))
    digits = "".join(random.choices(string.digits, k=10))
    return f"{letters}{digits}CN"


# Pre-seeded mock orders for query/track operations
_MOCK_ORDERS = [
    {
        "systemnumber": "SYS20260301001",
        "waybillnumber": "EV2145664012CN",
        "customernumber1": "DEMO-SZ-LA-001",
        "channelid": "HK_TNT",
        "countrycode": "US",
        "consigneename": "Alice Johnson",
        "consigneecity": "Los Angeles",
        "consigneeprovince": "CA",
        "status": "in_transit",
        "forecastweight": 5.2,
        "number": 2,
        "createdate": "2026-03-20 10:30:00",
    },
    {
        "systemnumber": "SYS20260301002",
        "waybillnumber": "EV8876543210CN",
        "customernumber1": "DEMO-SZ-LDN-002",
        "channelid": "DHL_EXPRESS",
        "countrycode": "GB",
        "consigneename": "Bob Smith",
        "consigneecity": "London",
        "consigneeprovince": "England",
        "status": "delivered",
        "forecastweight": 1.8,
        "number": 1,
        "createdate": "2026-03-15 14:20:00",
    },
    {
        "systemnumber": "SYS20260301003",
        "waybillnumber": "EV5544332211CN",
        "customernumber1": "DEMO-SZ-TKY-003",
        "channelid": "FEDEX_IP",
        "countrycode": "JP",
        "consigneename": "Tanaka Yuki",
        "consigneecity": "Tokyo",
        "consigneeprovince": "Tokyo",
        "status": "customs_clearance",
        "forecastweight": 12.0,
        "number": 3,
        "createdate": "2026-03-22 09:15:00",
    },
]

_MOCK_CHANNELS = [
    {"channelid": "HK_TNT", "channelname": "Hong Kong TNT Express", "countrycode": "ALL"},
    {"channelid": "DHL_EXPRESS", "channelname": "DHL International Express", "countrycode": "ALL"},
    {"channelid": "FEDEX_IP", "channelname": "FedEx International Priority", "countrycode": "ALL"},
    {"channelid": "UPS_WORLDWIDE", "channelname": "UPS Worldwide Express", "countrycode": "ALL"},
    {"channelid": "EMS_STANDARD", "channelname": "China EMS Standard", "countrycode": "ALL"},
    {"channelid": "SF_INTL", "channelname": "SF International Express", "countrycode": "ALL"},
    {"channelid": "YANWEN_SPECIAL", "channelname": "Yanwen Special Line", "countrycode": "US,GB,DE"},
    {"channelid": "CAINIAO_STD", "channelname": "Cainiao Standard Shipping", "countrycode": "ALL"},
]

_MOCK_DESTINATIONS = [
    {"code": "US", "name": "United States", "name_cn": "美国"},
    {"code": "GB", "name": "United Kingdom", "name_cn": "英国"},
    {"code": "DE", "name": "Germany", "name_cn": "德国"},
    {"code": "FR", "name": "France", "name_cn": "法国"},
    {"code": "JP", "name": "Japan", "name_cn": "日本"},
    {"code": "KR", "name": "South Korea", "name_cn": "韩国"},
    {"code": "AU", "name": "Australia", "name_cn": "澳大利亚"},
    {"code": "CA", "name": "Canada", "name_cn": "加拿大"},
    {"code": "RU", "name": "Russia", "name_cn": "俄罗斯"},
    {"code": "BR", "name": "Brazil", "name_cn": "巴西"},
]

_MOCK_CURRENCIES = [
    {"code": "USD", "name": "US Dollar", "name_cn": "美元"},
    {"code": "EUR", "name": "Euro", "name_cn": "欧元"},
    {"code": "GBP", "name": "British Pound", "name_cn": "英镑"},
    {"code": "JPY", "name": "Japanese Yen", "name_cn": "日元"},
    {"code": "CNY", "name": "Chinese Yuan", "name_cn": "人民币"},
    {"code": "AUD", "name": "Australian Dollar", "name_cn": "澳元"},
    {"code": "CAD", "name": "Canadian Dollar", "name_cn": "加元"},
]

_TRACKING_EVENTS = {
    "in_transit": [
        {"date": "2026-03-20 10:30:00", "event": "Order created", "event_cn": "订单已创建", "location": "Shenzhen, CN"},
        {"date": "2026-03-20 18:00:00", "event": "Picked up", "event_cn": "已揽收", "location": "Shenzhen Warehouse, CN"},
        {"date": "2026-03-21 06:00:00", "event": "Departed facility", "event_cn": "已离开处理中心", "location": "Shenzhen Airport, CN"},
        {"date": "2026-03-22 14:00:00", "event": "In transit", "event_cn": "运输中", "location": "Hong Kong Hub"},
        {"date": "2026-03-24 08:00:00", "event": "Arrived at destination country", "event_cn": "已到达目的国", "location": "Los Angeles, US"},
    ],
    "delivered": [
        {"date": "2026-03-15 14:20:00", "event": "Order created", "event_cn": "订单已创建", "location": "Shenzhen, CN"},
        {"date": "2026-03-15 20:00:00", "event": "Picked up", "event_cn": "已揽收", "location": "Shenzhen Warehouse, CN"},
        {"date": "2026-03-16 12:00:00", "event": "Departed facility", "event_cn": "已离开处理中心", "location": "Hong Kong Hub"},
        {"date": "2026-03-18 09:00:00", "event": "Customs cleared", "event_cn": "已清关", "location": "London Heathrow, GB"},
        {"date": "2026-03-19 10:00:00", "event": "Out for delivery", "event_cn": "派送中", "location": "London, GB"},
        {"date": "2026-03-19 14:30:00", "event": "Delivered", "event_cn": "已签收", "location": "London, GB"},
    ],
    "customs_clearance": [
        {"date": "2026-03-22 09:15:00", "event": "Order created", "event_cn": "订单已创建", "location": "Shenzhen, CN"},
        {"date": "2026-03-22 16:00:00", "event": "Picked up", "event_cn": "已揽收", "location": "Shenzhen Warehouse, CN"},
        {"date": "2026-03-23 08:00:00", "event": "Departed facility", "event_cn": "已离开处理中心", "location": "Shenzhen Airport, CN"},
        {"date": "2026-03-25 06:00:00", "event": "Arrived at customs", "event_cn": "到达海关", "location": "Tokyo Narita, JP"},
        {"date": "2026-03-25 10:00:00", "event": "Customs clearance in progress", "event_cn": "清关中", "location": "Tokyo Narita, JP"},
    ],
}


class MockLogisticsAPI:
    """Simulates the T6 cross-border logistics API.

    Response format follows the real API convention:
    - code: 0 = success, non-zero = failure
    - msg: human-readable message
    - data: response payload
    """

    @staticmethod
    def create_order(
        channel_id: str,
        customer_number: str,
        country_code: str,
        consignee_name: str,
        consignee_address: str,
        consignee_city: str,
        consignee_zipcode: str,
        consignee_province: str,
        pieces: int,
        weight: float,
        items: Optional[list[dict]] = None,
        is_battery: int = 0,
        is_magnet: int = 0,
        is_liquid: int = 0,
        is_powder: int = 0,
    ) -> dict:
        # Validate required fields
        required = {
            "channel_id": channel_id,
            "customer_number": customer_number,
            "country_code": country_code,
            "consignee_name": consignee_name,
            "consignee_address": consignee_address,
            "consignee_city": consignee_city,
            "consignee_zipcode": consignee_zipcode,
            "consignee_province": consignee_province,
        }
        missing = [k for k, v in required.items() if not v]
        if missing:
            return {
                "code": -1,
                "msg": f"Missing required fields: {', '.join(missing)}",
                "data": [],
            }

        valid_channels = {c["channelid"] for c in _MOCK_CHANNELS}
        if channel_id not in valid_channels:
            return {
                "code": -1,
                "msg": f"Invalid channel: {channel_id}. Valid: {', '.join(sorted(valid_channels))}",
                "data": [],
            }

        sys_number = _random_id("SYS")
        waybill = _waybill_number()

        return {
            "code": 0,
            "msg": "success",
            "data": [
                {
                    "code": 0,
                    "msg": "Order created successfully",
                    "customernumber": customer_number,
                    "systemnumber": sys_number,
                    "waybillnumber": waybill,
                    "shortnumber": waybill[:10],
                    "isRemote": random.choice([True, False]),
                }
            ],
        }

    @staticmethod
    def query_orders(
        page: int = 1,
        limit: int = 10,
        customer_number: Optional[str] = None,
        waybill_number: Optional[str] = None,
    ) -> dict:
        orders = _MOCK_ORDERS
        if customer_number:
            orders = [o for o in orders if customer_number.lower() in o["customernumber1"].lower()]
        if waybill_number:
            orders = [o for o in orders if waybill_number.lower() in o["waybillnumber"].lower()]

        start = (page - 1) * limit
        page_data = orders[start : start + limit]

        return {
            "code": 0,
            "msg": "success",
            "data": page_data,
            "total": len(orders),
            "page": page,
            "limit": limit,
        }

    @staticmethod
    def delete_order(
        customer_number: Optional[str] = None,
        waybill_number: Optional[str] = None,
        system_number: Optional[str] = None,
    ) -> dict:
        identifier = customer_number or waybill_number or system_number
        if not identifier:
            return {"code": -1, "msg": "Must provide at least one identifier", "data": []}

        found = any(
            o["customernumber1"] == identifier
            or o["waybillnumber"] == identifier
            or o["systemnumber"] == identifier
            for o in _MOCK_ORDERS
        )

        if not found:
            return {"code": -1, "msg": f"Order not found: {identifier}", "data": []}

        return {"code": 0, "msg": f"Order {identifier} deleted successfully", "data": []}

    @staticmethod
    def get_waybill_number(customer_numbers: list[str]) -> dict:
        results = []
        for cn in customer_numbers:
            match = next((o for o in _MOCK_ORDERS if o["customernumber1"] == cn), None)
            if match:
                results.append({
                    "customernumber": cn,
                    "systemnumber": match["systemnumber"],
                    "waybillnumber": match["waybillnumber"],
                })
            else:
                results.append({
                    "customernumber": cn,
                    "systemnumber": "",
                    "waybillnumber": "",
                    "msg": "Not found",
                })
        return {"code": 0, "msg": "success", "data": results}

    @staticmethod
    def track_shipment(
        waybill_numbers: Optional[list[str]] = None,
        system_numbers: Optional[list[str]] = None,
        customer_numbers: Optional[list[str]] = None,
    ) -> dict:
        identifiers = waybill_numbers or system_numbers or customer_numbers or []
        if not identifiers:
            return {"code": -1, "msg": "Must provide at least one tracking number", "data": []}

        results = []
        for ident in identifiers:
            match = next(
                (o for o in _MOCK_ORDERS
                 if ident in (o["waybillnumber"], o["systemnumber"], o["customernumber1"])),
                None,
            )
            if match:
                status = match["status"]
                tracks = _TRACKING_EVENTS.get(status, [])
                results.append({
                    "waybillnumber": match["waybillnumber"],
                    "systemnumber": match["systemnumber"],
                    "status": status,
                    "tracks": tracks,
                })
            else:
                results.append({
                    "waybillnumber": ident,
                    "status": "not_found",
                    "tracks": [],
                    "msg": f"No tracking info for {ident}",
                })
        return {"code": 0, "msg": "success", "data": results}

    @staticmethod
    def estimate_shipping_cost(
        channel_id: str,
        country_code: str,
        weight: float,
        pieces: int = 1,
        length: float = 0,
        width: float = 0,
        height: float = 0,
    ) -> dict:
        valid_channels = {c["channelid"] for c in _MOCK_CHANNELS}
        if channel_id not in valid_channels:
            return {"code": -1, "msg": f"Invalid channel: {channel_id}", "data": []}

        # Simulate pricing based on weight and destination
        base_rates = {
            "HK_TNT": 45.0, "DHL_EXPRESS": 55.0, "FEDEX_IP": 50.0,
            "UPS_WORLDWIDE": 52.0, "EMS_STANDARD": 25.0, "SF_INTL": 35.0,
            "YANWEN_SPECIAL": 18.0, "CAINIAO_STD": 15.0,
        }
        base = base_rates.get(channel_id, 40.0)

        # Volume weight (if dimensions provided)
        vol_weight = (length * width * height) / 5000 if all([length, width, height]) else 0
        billable_weight = max(weight, vol_weight)

        freight = round(base * billable_weight, 2)
        fuel_surcharge = round(freight * 0.125, 2)
        total = round(freight + fuel_surcharge, 2)

        return {
            "code": 0,
            "msg": "success",
            "data": [{
                "channelid": channel_id,
                "countrycode": country_code,
                "billable_weight": round(billable_weight, 2),
                "freight": freight,
                "fuel_surcharge": fuel_surcharge,
                "total": total,
                "currency": "CNY",
                "estimated_days": random.randint(3, 15),
            }],
        }

    @staticmethod
    def query_channels() -> dict:
        return {"code": 0, "msg": "success", "data": _MOCK_CHANNELS}

    @staticmethod
    def query_destinations() -> dict:
        return {"code": 0, "msg": "success", "data": _MOCK_DESTINATIONS}

    @staticmethod
    def query_currencies() -> dict:
        return {"code": 0, "msg": "success", "data": _MOCK_CURRENCIES}

    @staticmethod
    def get_order_fees(waybill_numbers: list[str]) -> dict:
        results = []
        for wbn in waybill_numbers:
            match = next((o for o in _MOCK_ORDERS if o["waybillnumber"] == wbn), None)
            if match:
                results.append({
                    "waybillnumber": wbn,
                    "freight": round(random.uniform(50, 500), 2),
                    "fuel_surcharge": round(random.uniform(5, 50), 2),
                    "insurance": 0.0,
                    "remote_fee": round(random.uniform(0, 100), 2) if random.random() > 0.7 else 0.0,
                    "total": 0,  # will be calculated
                    "currency": "CNY",
                })
                r = results[-1]
                r["total"] = round(r["freight"] + r["fuel_surcharge"] + r["insurance"] + r["remote_fee"], 2)
        return {"code": 0, "msg": "success", "data": results}
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_mock_api.py -v
```
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add logistics_agent/mock/ tests/test_mock_api.py
git commit -m "feat: implement mock logistics API layer with realistic T6 responses"
```

---

## Task 3: Order Tools

**Files:**
- Create: `logistics_agent/tools/order_tools.py`
- Create: `tests/test_order_tools.py`

- [ ] **Step 1: Write failing tests**

`tests/test_order_tools.py`:
```python
import pytest
from logistics_agent.tools.order_tools import (
    create_order,
    query_orders,
    delete_order,
    get_waybill_number,
)


def test_create_order_returns_dict():
    result = create_order(
        channel_id="HK_TNT",
        customer_number="TOOL-TEST-001",
        country_code="US",
        consignee_name="Test User",
        consignee_address="456 Test Ave",
        consignee_city="New York",
        consignee_zipcode="10001",
        consignee_province="NY",
        pieces=1,
        weight=1.5,
        items_json='[{"sku":"S1","cn_name":"test","en_name":"test","quantity":1,"price":10,"currency":"USD","weight":0.5}]',
    )
    assert result["code"] == 0
    assert "waybillnumber" in result["data"][0]


def test_query_orders_returns_list():
    result = query_orders(page=1, limit=5)
    assert result["code"] == 0
    assert isinstance(result["data"], list)


def test_delete_order_returns_status():
    result = delete_order(customer_number="DEMO-SZ-LA-001")
    assert result["code"] == 0


def test_get_waybill_number():
    result = get_waybill_number(customer_numbers="DEMO-SZ-LA-001,DEMO-SZ-LDN-002")
    assert result["code"] == 0
    assert len(result["data"]) == 2
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_order_tools.py -v
```
Expected: FAIL - `ModuleNotFoundError`

- [ ] **Step 3: Implement order tools**

`logistics_agent/tools/order_tools.py`:
```python
"""Order management tools for the logistics AI agent.

These functions are registered as ADK FunctionTools. Each function's docstring
is used by the LLM to understand when and how to call the tool.
Parameter types and descriptions guide the LLM in extracting values from
user messages.
"""

import json
from typing import Optional
from logistics_agent.mock import MockLogisticsAPI


def create_order(
    channel_id: str,
    customer_number: str,
    country_code: str,
    consignee_name: str,
    consignee_address: str,
    consignee_city: str,
    consignee_zipcode: str,
    consignee_province: str,
    pieces: int,
    weight: float,
    items_json: Optional[str] = None,
    is_battery: int = 0,
    is_magnet: int = 0,
    is_liquid: int = 0,
    is_powder: int = 0,
) -> dict:
    """Create a new shipping order in the logistics system.

    Use this tool when the user wants to create a new shipment, place an order,
    or send a package to a destination.

    Args:
        channel_id: Shipping channel ID (e.g., "HK_TNT", "DHL_EXPRESS", "FEDEX_IP").
            Use the query_channels tool first if unsure which channels are available.
        customer_number: Unique customer reference number for this order.
        country_code: 2-letter ISO country code of the destination (e.g., "US", "GB", "JP").
        consignee_name: Full name of the recipient.
        consignee_address: Street address of the recipient.
        consignee_city: City of the recipient.
        consignee_zipcode: Postal/ZIP code of the recipient.
        consignee_province: State or province of the recipient.
        pieces: Total number of packages.
        weight: Total weight in kilograms (KG).
        items_json: JSON string of items list. Each item: {"sku", "cn_name", "en_name", "quantity", "price", "currency", "weight"}.
        is_battery: Whether the shipment contains batteries (0=No, 1=Yes).
        is_magnet: Whether the shipment contains magnets (0=No, 1=Yes).
        is_liquid: Whether the shipment contains liquids (0=No, 1=Yes).
        is_powder: Whether the shipment contains powder (0=No, 1=Yes).

    Returns:
        Order creation result with system number and waybill number.
    """
    items = json.loads(items_json) if items_json else None
    return MockLogisticsAPI.create_order(
        channel_id=channel_id,
        customer_number=customer_number,
        country_code=country_code,
        consignee_name=consignee_name,
        consignee_address=consignee_address,
        consignee_city=consignee_city,
        consignee_zipcode=consignee_zipcode,
        consignee_province=consignee_province,
        pieces=pieces,
        weight=weight,
        items=items,
        is_battery=is_battery,
        is_magnet=is_magnet,
        is_liquid=is_liquid,
        is_powder=is_powder,
    )


def query_orders(
    page: int = 1,
    limit: int = 10,
    customer_number: Optional[str] = None,
    waybill_number: Optional[str] = None,
) -> dict:
    """Query and list shipping orders with optional filters.

    Use this tool when the user wants to look up orders, check order status,
    search for a specific shipment, or list recent orders.

    Args:
        page: Page number for pagination (starts at 1).
        limit: Number of orders per page (max 50).
        customer_number: Filter by customer reference number (partial match).
        waybill_number: Filter by waybill/tracking number (partial match).

    Returns:
        Paginated list of orders with their details and statuses.
    """
    return MockLogisticsAPI.query_orders(
        page=page,
        limit=limit,
        customer_number=customer_number,
        waybill_number=waybill_number,
    )


def delete_order(
    customer_number: Optional[str] = None,
    waybill_number: Optional[str] = None,
    system_number: Optional[str] = None,
) -> dict:
    """Delete a shipping order that has not been picked up yet.

    Use this tool when the user wants to cancel or delete an order.
    Only orders that have not been received/picked up can be deleted.
    Provide at least one identifier.

    Args:
        customer_number: Customer reference number of the order to delete.
        waybill_number: Waybill number of the order to delete.
        system_number: System number of the order to delete.

    Returns:
        Deletion result with success or failure message.
    """
    return MockLogisticsAPI.delete_order(
        customer_number=customer_number,
        waybill_number=waybill_number,
        system_number=system_number,
    )


def get_waybill_number(customer_numbers: str) -> dict:
    """Look up waybill numbers and system numbers for given customer reference numbers.

    Use this tool when the user has a customer reference number and wants to
    find the corresponding waybill/tracking number.

    Args:
        customer_numbers: Comma-separated customer reference numbers (e.g., "REF-001,REF-002").

    Returns:
        Mapping of customer numbers to their waybill and system numbers.
    """
    numbers = [n.strip() for n in customer_numbers.split(",")]
    return MockLogisticsAPI.get_waybill_number(numbers)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_order_tools.py -v
```
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add logistics_agent/tools/order_tools.py tests/test_order_tools.py
git commit -m "feat: implement order management tools (create, query, delete, waybill lookup)"
```

---

## Task 4: Tracking Tools

**Files:**
- Create: `logistics_agent/tools/tracking_tools.py`
- Create: `tests/test_tracking_tools.py`

- [ ] **Step 1: Write failing test**

`tests/test_tracking_tools.py`:
```python
from logistics_agent.tools.tracking_tools import track_shipment


def test_track_by_waybill():
    result = track_shipment(waybill_numbers="EV2145664012CN")
    assert result["code"] == 0
    assert result["data"][0]["status"] == "in_transit"
    assert len(result["data"][0]["tracks"]) > 0


def test_track_multiple():
    result = track_shipment(waybill_numbers="EV2145664012CN,EV8876543210CN")
    assert result["code"] == 0
    assert len(result["data"]) == 2


def test_track_not_found():
    result = track_shipment(waybill_numbers="NONEXIST123")
    assert result["code"] == 0
    assert result["data"][0]["status"] == "not_found"
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_tracking_tools.py -v
```

- [ ] **Step 3: Implement tracking tools**

`logistics_agent/tools/tracking_tools.py`:
```python
"""Shipment tracking tools for the logistics AI agent."""

from typing import Optional
from logistics_agent.mock import MockLogisticsAPI


def track_shipment(
    waybill_numbers: Optional[str] = None,
    system_numbers: Optional[str] = None,
    customer_numbers: Optional[str] = None,
) -> dict:
    """Track the shipping status and logistics events for one or more shipments.

    Use this tool when the user asks about shipping status, tracking information,
    where a package is, or delivery progress. Provide at least one type of identifier.

    Args:
        waybill_numbers: Comma-separated waybill/tracking numbers (e.g., "EV2145664012CN").
        system_numbers: Comma-separated system numbers.
        customer_numbers: Comma-separated customer reference numbers.

    Returns:
        Tracking details including status and chronological event history for each shipment.
    """
    wbn = [n.strip() for n in waybill_numbers.split(",")] if waybill_numbers else None
    sn = [n.strip() for n in system_numbers.split(",")] if system_numbers else None
    cn = [n.strip() for n in customer_numbers.split(",")] if customer_numbers else None
    return MockLogisticsAPI.track_shipment(
        waybill_numbers=wbn,
        system_numbers=sn,
        customer_numbers=cn,
    )
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_tracking_tools.py -v
```

- [ ] **Step 5: Commit**

```bash
git add logistics_agent/tools/tracking_tools.py tests/test_tracking_tools.py
git commit -m "feat: implement shipment tracking tool"
```

---

## Task 5: Pricing Tools

**Files:**
- Create: `logistics_agent/tools/pricing_tools.py`
- Create: `tests/test_pricing_tools.py`

- [ ] **Step 1: Write failing test**

`tests/test_pricing_tools.py`:
```python
from logistics_agent.tools.pricing_tools import estimate_shipping_cost


def test_estimate_basic():
    result = estimate_shipping_cost(
        channel_id="DHL_EXPRESS",
        country_code="US",
        weight=5.0,
        pieces=1,
    )
    assert result["code"] == 0
    data = result["data"][0]
    assert data["freight"] > 0
    assert data["total"] > data["freight"]  # surcharge added


def test_estimate_with_dimensions():
    result = estimate_shipping_cost(
        channel_id="FEDEX_IP",
        country_code="JP",
        weight=2.0,
        pieces=1,
        length=50,
        width=40,
        height=30,
    )
    assert result["code"] == 0
    # volume weight = 50*40*30/5000 = 12, should be used instead of 2.0
    assert result["data"][0]["billable_weight"] == 12.0


def test_estimate_invalid_channel():
    result = estimate_shipping_cost(
        channel_id="INVALID_CHANNEL",
        country_code="US",
        weight=1.0,
    )
    assert result["code"] != 0
```

- [ ] **Step 2: Run tests, verify failure, implement, verify pass**

`logistics_agent/tools/pricing_tools.py`:
```python
"""Shipping cost estimation tools for the logistics AI agent."""

from logistics_agent.mock import MockLogisticsAPI


def estimate_shipping_cost(
    channel_id: str,
    country_code: str,
    weight: float,
    pieces: int = 1,
    length: float = 0,
    width: float = 0,
    height: float = 0,
) -> dict:
    """Estimate the shipping cost for a package through a specific channel.

    Use this tool when the user asks about shipping rates, how much it costs
    to ship something, or wants to compare pricing between channels.

    Args:
        channel_id: Shipping channel ID (e.g., "HK_TNT", "DHL_EXPRESS").
            Use query_channels tool first if unsure which channels are available.
        country_code: 2-letter ISO destination country code (e.g., "US", "GB").
        weight: Package weight in kilograms (KG).
        pieces: Number of packages (default 1).
        length: Package length in centimeters (CM), for volumetric weight calculation.
        width: Package width in centimeters (CM).
        height: Package height in centimeters (CM).

    Returns:
        Cost breakdown including freight, fuel surcharge, total, and estimated delivery days.
    """
    return MockLogisticsAPI.estimate_shipping_cost(
        channel_id=channel_id,
        country_code=country_code,
        weight=weight,
        pieces=pieces,
        length=length,
        width=width,
        height=height,
    )
```

- [ ] **Step 3: Run tests**

```bash
pytest tests/test_pricing_tools.py -v
```

- [ ] **Step 4: Commit**

```bash
git add logistics_agent/tools/pricing_tools.py tests/test_pricing_tools.py
git commit -m "feat: implement shipping cost estimation tool"
```

---

## Task 6: Reference Data Tools

**Files:**
- Create: `logistics_agent/tools/reference_tools.py`
- Create: `tests/test_reference_tools.py`

- [ ] **Step 1: Write failing test**

`tests/test_reference_tools.py`:
```python
from logistics_agent.tools.reference_tools import (
    query_channels,
    query_destinations,
    query_currencies,
)


def test_query_channels():
    result = query_channels()
    assert result["code"] == 0
    assert any(c["channelid"] == "DHL_EXPRESS" for c in result["data"])


def test_query_destinations():
    result = query_destinations()
    assert result["code"] == 0
    assert any(d["code"] == "US" for d in result["data"])


def test_query_currencies():
    result = query_currencies()
    assert result["code"] == 0
    assert any(c["code"] == "USD" for c in result["data"])
```

- [ ] **Step 2: Implement reference tools**

`logistics_agent/tools/reference_tools.py`:
```python
"""Reference data query tools for the logistics AI agent."""

from logistics_agent.mock import MockLogisticsAPI


def query_channels() -> dict:
    """Query all available shipping channels.

    Use this tool when the user asks what shipping options are available,
    which carriers can be used, or before creating an order to find the
    right channel_id.

    Returns:
        List of available channels with their IDs, names, and supported countries.
    """
    return MockLogisticsAPI.query_channels()


def query_destinations() -> dict:
    """Query all supported destination countries.

    Use this tool when the user asks which countries can be shipped to,
    or to look up a country code.

    Returns:
        List of supported countries with ISO codes and names.
    """
    return MockLogisticsAPI.query_destinations()


def query_currencies() -> dict:
    """Query all supported currencies for declarations and payments.

    Use this tool when the user needs to know which currencies are supported
    for customs declarations or payment.

    Returns:
        List of supported currencies with codes and names.
    """
    return MockLogisticsAPI.query_currencies()
```

- [ ] **Step 3: Run tests**

```bash
pytest tests/test_reference_tools.py -v
```

- [ ] **Step 4: Commit**

```bash
git add logistics_agent/tools/reference_tools.py tests/test_reference_tools.py
git commit -m "feat: implement reference data query tools (channels, destinations, currencies)"
```

---

## Task 7: Agent Definitions (Core)

**Files:**
- Create: `logistics_agent/agent.py`

This is the central piece - defines root_agent and all sub-agents.

- [ ] **Step 1: Implement agent.py**

`logistics_agent/agent.py`:
```python
"""Logistics AI Agent - Multi-agent system for cross-border shipping operations.

Architecture:
    root_agent (coordinator)
    ├── order_agent      - Create, query, delete orders
    ├── tracking_agent   - Track shipments
    ├── pricing_agent    - Estimate shipping costs
    └── reference_agent  - Query channels, destinations, currencies
"""

from google.adk.agents import Agent

from .tools.order_tools import create_order, query_orders, delete_order, get_waybill_number
from .tools.tracking_tools import track_shipment
from .tools.pricing_tools import estimate_shipping_cost
from .tools.reference_tools import query_channels, query_destinations, query_currencies

MODEL = "gemini-2.5-flash"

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
- If a package is not found, suggest the user verify the tracking number.

Format tracking results with timestamps and locations for easy reading.""",
    tools=[track_shipment],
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
    tools=[estimate_shipping_cost],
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

Guidelines:
- Respond in the same language the user uses (Chinese or English).
- For complex workflows (e.g., "ship from Shenzhen to LA"), break it down:
  1. First check available channels (reference_agent)
  2. Then estimate cost (pricing_agent)
  3. Then create the order (order_agent)
- Always confirm critical actions (order creation, deletion) before executing.
- If a user's request is ambiguous, ask for clarification.

You are helpful, professional, and efficient.""",
    sub_agents=[order_agent, tracking_agent, pricing_agent, reference_agent],
)
```

- [ ] **Step 2: Verify the agent module loads (syntax check)**

```bash
cd /Users/baichaowei/work/logistics-ai-agent
source .venv/bin/activate
python -c "from logistics_agent.agent import root_agent; print(f'Agent: {root_agent.name}, Sub-agents: {[a.name for a in root_agent.sub_agents]}')"
```
Expected: `Agent: logistics_coordinator, Sub-agents: ['order_agent', 'tracking_agent', 'pricing_agent', 'reference_agent']`

- [ ] **Step 3: Commit**

```bash
git add logistics_agent/agent.py logistics_agent/__init__.py
git commit -m "feat: define multi-agent architecture with coordinator and 4 specialized sub-agents"
```

---

## Task 8: Update tools/__init__.py and Run Full Test Suite

**Files:**
- Modify: `logistics_agent/tools/__init__.py`

- [ ] **Step 1: Ensure tools/__init__.py exports everything**

Verify `logistics_agent/tools/__init__.py` has all imports (written in Task 1, verify correctness):
```python
from .order_tools import create_order, query_orders, delete_order, get_waybill_number
from .tracking_tools import track_shipment
from .pricing_tools import estimate_shipping_cost
from .reference_tools import query_channels, query_destinations, query_currencies
```

- [ ] **Step 2: Run full test suite**

```bash
pytest tests/ -v
```
Expected: ALL PASS

- [ ] **Step 3: Commit if any changes**

```bash
git add -A
git commit -m "chore: verify full test suite passes"
```

---

## Task 9: Deployment Script & Cloud Run Setup

**Files:**
- Create: `deploy.sh`

- [ ] **Step 1: Create deploy.sh**

`deploy.sh`:
```bash
#!/usr/bin/env bash
set -euo pipefail

# Configuration
PROJECT_ID="${GOOGLE_CLOUD_PROJECT:-narralayer-ai}"
REGION="${GOOGLE_CLOUD_REGION:-us-central1}"
SERVICE_NAME="logistics-ai-agent"

echo "=== Deploying Logistics AI Agent to Cloud Run ==="
echo "Project: $PROJECT_ID"
echo "Region:  $REGION"
echo "Service: $SERVICE_NAME"
echo ""

# Ensure correct project
gcloud config set project "$PROJECT_ID"

# Enable required APIs (idempotent)
echo "Enabling required APIs..."
gcloud services enable \
    run.googleapis.com \
    cloudbuild.googleapis.com \
    artifactregistry.googleapis.com \
    aiplatform.googleapis.com \
    --quiet

# Deploy using ADK CLI
echo "Deploying to Cloud Run..."
adk deploy cloud_run \
    --project="$PROJECT_ID" \
    --region="$REGION" \
    --service_name="$SERVICE_NAME" \
    --with_ui \
    ./logistics_agent

echo ""
echo "=== Deployment complete ==="
echo "Visit the URL above to access the agent UI"
```

- [ ] **Step 2: Make deploy.sh executable**

```bash
chmod +x deploy.sh
```

- [ ] **Step 3: Commit**

```bash
git add deploy.sh
git commit -m "feat: add one-click Cloud Run deployment script"
```

---

## Task 10: README

**Files:**
- Create: `README.md`

- [ ] **Step 1: Write README.md**

`README.md`:
````markdown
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
- Google Cloud SDK (`gcloud`) configured
- A Gemini API key or GCP project with Vertex AI enabled

### Local Development

```bash
# Clone and install
git clone <repo-url>
cd logistics-ai-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Set API key (get one from https://aistudio.google.com/apikey)
export GOOGLE_API_KEY="your-key-here"

# Run locally with ADK dev UI
adk web ./logistics_agent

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
````

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add README with architecture, setup, and design decisions"
```

---

## Task 11: Create GitHub Repository & Push

- [ ] **Step 1: Create GitHub repo**

```bash
cd /Users/baichaowei/work/logistics-ai-agent
gh repo create logistics-ai-agent --public --source=. --push --description "Multi-agent AI system for cross-border logistics, built with Google ADK"
```

- [ ] **Step 2: Verify repo is accessible**

```bash
gh repo view --web
```

---

## Task 12: Deploy to Cloud Run & Verify

- [ ] **Step 1: Set up environment for deployment**

```bash
export GOOGLE_CLOUD_PROJECT=narralayer-ai
export GOOGLE_CLOUD_LOCATION=us-central1
export GOOGLE_GENAI_USE_VERTEXAI=True
gcloud auth application-default login
```

- [ ] **Step 2: Enable required APIs**

```bash
gcloud services enable \
    run.googleapis.com \
    cloudbuild.googleapis.com \
    artifactregistry.googleapis.com \
    aiplatform.googleapis.com \
    --project=narralayer-ai --quiet
```

- [ ] **Step 3: Deploy**

```bash
./deploy.sh
```

- [ ] **Step 4: Test the deployed agent**

Open the Cloud Run URL in browser. Test these prompts:
1. "What shipping channels are available?"
2. "Track shipment EV2145664012CN"
3. "How much to ship 5kg to the US via DHL Express?"
4. "Create a shipment to Los Angeles, CA 90001, recipient: John Doe, 2 pieces, 3.5kg, via HK_TNT"

- [ ] **Step 5: Add deployed URL to README and push**

```bash
# After confirming deployment works, update README with live URL
git add README.md
git commit -m "docs: add live demo URL"
git push
```
