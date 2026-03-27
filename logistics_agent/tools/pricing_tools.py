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
        channel_id=channel_id, country_code=country_code, weight=weight,
        pieces=pieces, length=length, width=width, height=height,
    )
