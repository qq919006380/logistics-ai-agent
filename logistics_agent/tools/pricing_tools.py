"""Shipping cost estimation tools for the logistics AI agent."""

from logistics_agent.dependencies import api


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
    return api.estimate_shipping_cost(
        channel_id=channel_id, country_code=country_code, weight=weight,
        pieces=pieces, length=length, width=width, height=height,
    )


def compare_shipping_costs(
    channel_ids: str,
    country_code: str,
    weight: float,
    pieces: int = 1,
    length: float = 0,
    width: float = 0,
    height: float = 0,
) -> dict:
    """Compare shipping costs across multiple channels in a single call.

    Use this tool when the user wants to compare rates, find the cheapest
    option, or get quotes from multiple carriers at once.

    Args:
        channel_ids: Comma-separated channel IDs (e.g., "DHL_EXPRESS,FEDEX_IP,HK_TNT").
        country_code: 2-letter ISO destination country code.
        weight: Package weight in kilograms (KG).
        pieces: Number of packages (default 1).
        length: Package length in centimeters (CM).
        width: Package width in centimeters (CM).
        height: Package height in centimeters (CM).

    Returns:
        Cost comparison sorted by total price (cheapest first).
    """
    channels = [c.strip() for c in channel_ids.split(",") if c.strip()]
    if not channels:
        return {"code": -1, "msg": "channel_ids must not be empty", "data": []}
    results = []
    errors = []
    for cid in channels:
        result = api.estimate_shipping_cost(
            channel_id=cid, country_code=country_code,
            weight=weight, pieces=pieces,
            length=length, width=width, height=height,
        )
        if result["code"] == 0:
            results.extend(result["data"])
        else:
            errors.append({"channelid": cid, "msg": result["msg"]})
    results.sort(key=lambda x: x["total"])
    response = {"code": 0, "msg": "success", "data": results}
    if errors:
        response["errors"] = errors
    return response
