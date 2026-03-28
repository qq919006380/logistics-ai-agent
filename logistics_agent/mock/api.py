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


_FUEL_SURCHARGE_RATE = 0.125  # 12.5% industry standard
_VOLUMETRIC_DIVISOR = 5000    # cm³/kg for express shipping


def _random_id(prefix: str = "", length: int = 13) -> str:
    digits = "".join(random.choices(string.digits, k=length))
    return f"{prefix}{digits}"


def _waybill_number() -> str:
    letters = "".join(random.choices(string.ascii_uppercase, k=2))
    digits = "".join(random.choices(string.digits, k=10))
    return f"{letters}{digits}CN"


_MOCK_ORDERS = [
    {
        "systemnumber": "SYS20260301001",
        "waybillnumber": "EV2145664012CN",
        "customernumber1": "DEMO-SZ-LA-001",
        "channelid": "HK_TNT",
        "countrycode": "US",
        "consigneename": "Alice Johnson",
        "consigneeaddress": "456 Sunset Blvd",
        "consigneecity": "Los Angeles",
        "consigneezipcode": "90028",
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
        "consigneeaddress": "221B Baker Street",
        "consigneecity": "London",
        "consigneezipcode": "NW1 6XE",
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
        "consigneeaddress": "1-1 Marunouchi, Chiyoda-ku",
        "consigneecity": "Tokyo",
        "consigneezipcode": "100-0005",
        "consigneeprovince": "Tokyo",
        "status": "customs_clearance",
        "forecastweight": 12.0,
        "number": 3,
        "createdate": "2026-03-22 09:15:00",
    },
]

_MOCK_CHANNELS = [
    {"channelid": "HK_TNT", "channelname": "Hong Kong TNT Express", "channelname_cn": "香港TNT快递", "countrycode": "ALL"},
    {"channelid": "DHL_EXPRESS", "channelname": "DHL International Express", "channelname_cn": "DHL国际快递", "countrycode": "ALL"},
    {"channelid": "FEDEX_IP", "channelname": "FedEx International Priority", "channelname_cn": "联邦快递国际优先", "countrycode": "ALL"},
    {"channelid": "UPS_WORLDWIDE", "channelname": "UPS Worldwide Express", "channelname_cn": "UPS全球快递", "countrycode": "ALL"},
    {"channelid": "EMS_STANDARD", "channelname": "China EMS Standard", "channelname_cn": "EMS国际标准", "countrycode": "ALL"},
    {"channelid": "SF_INTL", "channelname": "SF International Express", "channelname_cn": "顺丰国际快递", "countrycode": "ALL"},
    {"channelid": "YANWEN_SPECIAL", "channelname": "Yanwen Special Line", "channelname_cn": "燕文专线", "countrycode": "US,GB,DE"},
    {"channelid": "CAINIAO_STD", "channelname": "Cainiao Standard Shipping", "channelname_cn": "菜鸟标准快递", "countrycode": "ALL"},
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

_VALID_CHANNEL_IDS = {c["channelid"] for c in _MOCK_CHANNELS}
_VALID_COUNTRY_CODES = {d["code"] for d in _MOCK_DESTINATIONS}

_BASE_RATES = {
    "HK_TNT": 45.0, "DHL_EXPRESS": 55.0, "FEDEX_IP": 50.0, "UPS_WORLDWIDE": 52.0,
    "EMS_STANDARD": 25.0, "SF_INTL": 35.0, "YANWEN_SPECIAL": 18.0, "CAINIAO_STD": 15.0,
}
_CHANNEL_DELIVERY_DAYS = {
    "HK_TNT": 7, "DHL_EXPRESS": 5, "FEDEX_IP": 5, "UPS_WORLDWIDE": 6,
    "EMS_STANDARD": 12, "SF_INTL": 8, "YANWEN_SPECIAL": 15, "CAINIAO_STD": 18,
}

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
    """Simulates the T6 cross-border logistics API."""

    @staticmethod
    def _find_order(identifier: str) -> Optional[dict]:
        return next(
            (
                order
                for order in _MOCK_ORDERS
                if identifier
                in (
                    order["customernumber1"],
                    order["waybillnumber"],
                    order["systemnumber"],
                )
            ),
            None,
        )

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
            return {"code": -1, "msg": f"Missing required fields: {', '.join(missing)}", "data": []}

        if channel_id not in _VALID_CHANNEL_IDS:
            return {"code": -1, "msg": f"Invalid channel: {channel_id}. Valid: {', '.join(sorted(_VALID_CHANNEL_IDS))}", "data": []}

        if country_code not in _VALID_COUNTRY_CODES:
            return {"code": -1, "msg": f"Unsupported destination: {country_code}. Use query_destinations to see supported countries.", "data": []}

        if any(o["customernumber1"] == customer_number for o in _MOCK_ORDERS):
            return {"code": -1, "msg": f"Duplicate customer number: {customer_number}. Each order must have a unique reference.", "data": []}

        if pieces < 1:
            return {"code": -1, "msg": "pieces must be at least 1", "data": []}
        if weight <= 0:
            return {"code": -1, "msg": "weight must be greater than 0", "data": []}

        sys_number = _random_id("SYS")
        waybill = _waybill_number()
        createdate = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_order = {
            "systemnumber": sys_number,
            "waybillnumber": waybill,
            "customernumber1": customer_number,
            "channelid": channel_id,
            "countrycode": country_code,
            "consigneename": consignee_name,
            "consigneeaddress": consignee_address,
            "consigneecity": consignee_city,
            "consigneezipcode": consignee_zipcode,
            "consigneeprovince": consignee_province,
            "status": "created",
            "forecastweight": weight,
            "number": pieces,
            "createdate": createdate,
        }
        _MOCK_ORDERS.append(new_order)
        return {
            "code": 0,
            "msg": "success",
            "data": [{
                "code": 0,
                "msg": "Order created successfully",
                "customernumber": customer_number,
                "systemnumber": sys_number,
                "waybillnumber": waybill,
                "shortnumber": waybill[:10],
                "isRemote": False,
            }],
        }

    @staticmethod
    def query_orders(page: int = 1, limit: int = 10, customer_number: Optional[str] = None, waybill_number: Optional[str] = None) -> dict:
        if page < 1:
            page = 1
        if limit < 1:
            limit = 10
        elif limit > 50:
            limit = 50
        orders = _MOCK_ORDERS
        if customer_number:
            orders = [o for o in orders if customer_number.lower() in o["customernumber1"].lower()]
        if waybill_number:
            orders = [o for o in orders if waybill_number.lower() in o["waybillnumber"].lower()]
        has_filter = bool(customer_number or waybill_number)
        start = (page - 1) * limit
        page_data = orders[start : start + limit]
        result = {"code": 0, "msg": "success", "data": page_data, "total": len(orders), "page": page, "limit": limit}
        if has_filter and not page_data:
            all_orders = _MOCK_ORDERS[:limit]
            result["msg"] = "No orders matched your filter. Here are all available orders."
            result["available_orders"] = all_orders
        return result

    @staticmethod
    def delete_order(customer_number: Optional[str] = None, waybill_number: Optional[str] = None, system_number: Optional[str] = None) -> dict:
        identifier = customer_number or waybill_number or system_number
        if not identifier:
            return {"code": -1, "msg": "Must provide at least one identifier", "data": []}
        match = MockLogisticsAPI._find_order(identifier)
        if not match:
            return {"code": -1, "msg": f"Order not found: {identifier}", "data": []}
        if match.get("status") not in {"created", "draft"}:
            return {"code": -1, "msg": f"Order {identifier} cannot be deleted after pickup", "data": []}
        _MOCK_ORDERS.remove(match)
        return {"code": 0, "msg": f"Order {identifier} deleted successfully", "data": []}

    @staticmethod
    def get_waybill_number(customer_numbers: list[str]) -> dict:
        results = []
        for cn in customer_numbers:
            match = MockLogisticsAPI._find_order(cn)
            if match:
                results.append({"customernumber": cn, "systemnumber": match["systemnumber"], "waybillnumber": match["waybillnumber"]})
            else:
                results.append({"customernumber": cn, "systemnumber": "", "waybillnumber": "", "msg": "Not found"})
        return {"code": 0, "msg": "success", "data": results}

    @staticmethod
    def track_shipment(waybill_numbers: Optional[list[str]] = None, system_numbers: Optional[list[str]] = None, customer_numbers: Optional[list[str]] = None) -> dict:
        identifiers = waybill_numbers or system_numbers or customer_numbers or []
        if not identifiers:
            return {"code": -1, "msg": "Must provide at least one tracking number", "data": []}
        results = []
        for ident in identifiers:
            match = MockLogisticsAPI._find_order(ident)
            if match:
                status = match["status"]
                tracks = _TRACKING_EVENTS.get(status, [
                    {
                        "date": match["createdate"],
                        "event": "Order created",
                        "event_cn": "订单已创建",
                        "location": "Shenzhen, CN",
                    }
                ])
                results.append({"waybillnumber": match["waybillnumber"], "systemnumber": match["systemnumber"], "status": status, "tracks": tracks})
            else:
                results.append({"waybillnumber": ident, "status": "not_found", "tracks": [], "msg": f"No tracking info for {ident}"})
        return {"code": 0, "msg": "success", "data": results}

    @staticmethod
    def estimate_shipping_cost(channel_id: str, country_code: str, weight: float, pieces: int = 1, length: float = 0, width: float = 0, height: float = 0) -> dict:
        if channel_id not in _VALID_CHANNEL_IDS:
            return {"code": -1, "msg": f"Invalid channel: {channel_id}", "data": []}
        if country_code not in _VALID_COUNTRY_CODES:
            return {"code": -1, "msg": f"Unsupported destination: {country_code}", "data": []}
        if weight <= 0:
            return {"code": -1, "msg": "weight must be greater than 0", "data": []}
        base = _BASE_RATES.get(channel_id, 40.0)
        vol_weight = (length * width * height) / _VOLUMETRIC_DIVISOR if all([length, width, height]) else 0
        billable_weight = max(weight, vol_weight)
        freight = round(base * billable_weight, 2)
        fuel_surcharge = round(freight * _FUEL_SURCHARGE_RATE, 2)
        total = round(freight + fuel_surcharge, 2)
        estimated_days = _CHANNEL_DELIVERY_DAYS.get(channel_id, 10)
        return {"code": 0, "msg": "success", "data": [{"channelid": channel_id, "countrycode": country_code, "billable_weight": round(billable_weight, 2), "freight": freight, "fuel_surcharge": fuel_surcharge, "total": total, "currency": "CNY", "estimated_days": estimated_days}]}

    @staticmethod
    def query_channels() -> dict:
        return {"code": 0, "msg": "success", "data": _MOCK_CHANNELS}

    @staticmethod
    def query_destinations() -> dict:
        return {"code": 0, "msg": "success", "data": _MOCK_DESTINATIONS}

    @staticmethod
    def query_currencies() -> dict:
        return {"code": 0, "msg": "success", "data": _MOCK_CURRENCIES}

