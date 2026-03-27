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
    result = delete_order(customer_number="DEMO-SZ-LA-001")
    assert result["code"] == 0


def test_get_waybill_number():
    result = get_waybill_number(customer_numbers="DEMO-SZ-LA-001,DEMO-SZ-LDN-002")
    assert result["code"] == 0
    assert len(result["data"]) == 2
