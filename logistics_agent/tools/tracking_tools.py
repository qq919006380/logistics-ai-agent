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
    return MockLogisticsAPI.track_shipment(waybill_numbers=wbn, system_numbers=sn, customer_numbers=cn)
