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
