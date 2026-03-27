from logistics_agent.tools.pricing_tools import estimate_shipping_cost


def test_estimate_basic():
    result = estimate_shipping_cost(channel_id="DHL_EXPRESS", country_code="US", weight=5.0, pieces=1)
    assert result["code"] == 0
    data = result["data"][0]
    assert data["freight"] > 0
    assert data["total"] > data["freight"]


def test_estimate_with_dimensions():
    result = estimate_shipping_cost(channel_id="FEDEX_IP", country_code="JP", weight=2.0, pieces=1, length=50, width=40, height=30)
    assert result["code"] == 0
    assert result["data"][0]["billable_weight"] == 12.0


def test_estimate_invalid_channel():
    result = estimate_shipping_cost(channel_id="INVALID_CHANNEL", country_code="US", weight=1.0)
    assert result["code"] != 0
