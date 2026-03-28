"""Order management tools for the logistics AI agent."""

import json
from typing import Optional
from logistics_agent.dependencies import api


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
    if items_json:
        try:
            items = json.loads(items_json)
        except json.JSONDecodeError:
            return {"code": -1, "msg": "Invalid items_json: must be valid JSON array", "data": []}
        if not isinstance(items, list):
            return {"code": -1, "msg": "Invalid items_json: must decode to a JSON array", "data": []}
    else:
        items = None
    return api.create_order(
        channel_id=channel_id, customer_number=customer_number, country_code=country_code,
        consignee_name=consignee_name, consignee_address=consignee_address,
        consignee_city=consignee_city, consignee_zipcode=consignee_zipcode,
        consignee_province=consignee_province, pieces=pieces, weight=weight,
        items=items, is_battery=is_battery, is_magnet=is_magnet,
        is_liquid=is_liquid, is_powder=is_powder,
    )


def query_orders(page: int = 1, limit: int = 10, customer_number: Optional[str] = None, waybill_number: Optional[str] = None) -> dict:
    """Query and list shipping orders with optional filters.

    Use this tool when the user wants to look up orders, check order status, or list recent orders.

    Args:
        page: Page number for pagination (starts at 1).
        limit: Number of orders per page (max 50).
        customer_number: Filter by customer reference number (partial match).
        waybill_number: Filter by waybill/tracking number (partial match).

    Returns:
        Paginated list of orders with their details and statuses.
    """
    return api.query_orders(page=page, limit=limit, customer_number=customer_number, waybill_number=waybill_number)


def delete_order(customer_number: Optional[str] = None, waybill_number: Optional[str] = None, system_number: Optional[str] = None) -> dict:
    """Delete a shipping order that has not been picked up yet.

    Use this tool when the user wants to cancel or delete an order. Provide at least one identifier.

    Args:
        customer_number: Customer reference number of the order to delete.
        waybill_number: Waybill number of the order to delete.
        system_number: System number of the order to delete.

    Returns:
        Deletion result with success or failure message.
    """
    if not any([customer_number, waybill_number, system_number]):
        return {"code": -1, "msg": "Must provide at least one identifier (customer_number, waybill_number, or system_number)", "data": []}
    return api.delete_order(customer_number=customer_number, waybill_number=waybill_number, system_number=system_number)


def get_waybill_number(customer_numbers: str) -> dict:
    """Look up waybill numbers for given customer reference numbers.

    Args:
        customer_numbers: Comma-separated customer reference numbers (e.g., "REF-001,REF-002").

    Returns:
        Mapping of customer numbers to their waybill and system numbers.
    """
    numbers = [n.strip() for n in customer_numbers.split(",") if n.strip()]
    if not numbers:
        return {"code": -1, "msg": "customer_numbers must not be empty", "data": []}
    return api.get_waybill_number(numbers)
