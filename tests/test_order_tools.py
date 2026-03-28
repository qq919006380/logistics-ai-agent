from logistics_agent.tools.order_tools import create_order, query_orders, delete_order, get_waybill_number


def test_create_order_returns_dict():
    result = create_order(
        channel_id="HK_TNT", customer_number="TOOL-TEST-001", country_code="US",
        consignee_name="Test User", consignee_address="456 Test Ave",
        consignee_city="New York", consignee_zipcode="10001", consignee_province="NY",
        pieces=1, weight=1.5,
        items_json='[{"sku":"S1","cn_name":"test","en_name":"test","quantity":1,"price":10,"currency":"USD","weight":0.5}]',
    )
    assert result["code"] == 0
    assert "waybillnumber" in result["data"][0]


def test_query_orders_returns_list():
    result = query_orders(page=1, limit=5)
    assert result["code"] == 0
    assert isinstance(result["data"], list)


def test_delete_order_returns_status():
    create_result = create_order(
        channel_id="HK_TNT",
        customer_number="TOOL-DELETE-001",
        country_code="US",
        consignee_name="Tool User",
        consignee_address="789 Tool Ave",
        consignee_city="Los Angeles",
        consignee_zipcode="90003",
        consignee_province="CA",
        pieces=1,
        weight=1.25,
    )
    assert create_result["code"] == 0

    result = delete_order(customer_number="TOOL-DELETE-001")
    assert result["code"] == 0


def test_get_waybill_number():
    result = get_waybill_number(customer_numbers="DEMO-SZ-LA-001,DEMO-SZ-LDN-002")
    assert result["code"] == 0
    assert len(result["data"]) == 2


def test_create_order_rejects_invalid_items_json():
    result = create_order(
        channel_id="HK_TNT",
        customer_number="TOOL-TEST-INVALID",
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


def test_create_order_rejects_non_array_items_json():
    result = create_order(
        channel_id="HK_TNT",
        customer_number="TOOL-TEST-INVALID-2",
        country_code="US",
        consignee_name="Test User",
        consignee_address="456 Test Ave",
        consignee_city="New York",
        consignee_zipcode="10001",
        consignee_province="NY",
        pieces=1,
        weight=1.5,
        items_json='{"sku":"S1"}',
    )
    assert result["code"] == -1
    assert "JSON array" in result["msg"]
