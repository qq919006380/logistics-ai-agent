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
        assert result["data"][0]["waybillnumber"]
        assert result["data"][0]["systemnumber"]

    def test_create_order_missing_required_field(self):
        result = MockLogisticsAPI.create_order(
            channel_id="HK_TNT",
            customer_number="TEST-002",
            country_code="",
            consignee_name="John Doe",
            consignee_address="123 Main St",
            consignee_city="Los Angeles",
            consignee_zipcode="90001",
            consignee_province="CA",
            pieces=1,
            weight=2.5,
        )
        assert result["code"] != 0

    def test_create_order_can_be_queried_tracked_and_deleted(self):
        customer_number = "FLOW-001"
        result = MockLogisticsAPI.create_order(
            channel_id="HK_TNT",
            customer_number=customer_number,
            country_code="US",
            consignee_name="John Doe",
            consignee_address="123 Main St",
            consignee_city="Los Angeles",
            consignee_zipcode="90001",
            consignee_province="CA",
            pieces=1,
            weight=2.5,
        )
        waybill_number = result["data"][0]["waybillnumber"]

        queried = MockLogisticsAPI.query_orders(customer_number=customer_number)
        assert any(order["customernumber1"] == customer_number for order in queried["data"])

        tracked = MockLogisticsAPI.track_shipment(waybill_numbers=[waybill_number])
        assert tracked["data"][0]["status"] == "created"
        assert tracked["data"][0]["tracks"]

        deleted = MockLogisticsAPI.delete_order(customer_number=customer_number)
        assert deleted["code"] == 0

        queried_after_delete = MockLogisticsAPI.query_orders(customer_number=customer_number)
        assert queried_after_delete["data"] == []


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
        customer_number = "DELETE-001"
        created = MockLogisticsAPI.create_order(
            channel_id="HK_TNT",
            customer_number=customer_number,
            country_code="US",
            consignee_name="Jane Doe",
            consignee_address="456 Main St",
            consignee_city="Los Angeles",
            consignee_zipcode="90002",
            consignee_province="CA",
            pieces=1,
            weight=1.0,
        )
        assert created["code"] == 0

        result = MockLogisticsAPI.delete_order(customer_number=customer_number)
        assert result["code"] == 0

    def test_delete_order_not_found(self):
        result = MockLogisticsAPI.delete_order(customer_number="NONEXIST-999")
        assert result["code"] != 0

    def test_delete_order_rejects_picked_up_orders(self):
        result = MockLogisticsAPI.delete_order(customer_number="DEMO-SZ-LA-001")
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
