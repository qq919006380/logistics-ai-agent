from logistics_agent.tools.reference_tools import query_channels, query_destinations, query_currencies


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
