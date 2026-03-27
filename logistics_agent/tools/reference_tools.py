"""Reference data query tools for the logistics AI agent."""

from logistics_agent.mock import MockLogisticsAPI


def query_channels() -> dict:
    """Query all available shipping channels.

    Use this tool when the user asks what shipping options are available,
    which carriers can be used, or before creating an order to find the right channel_id.

    Returns:
        List of available channels with their IDs, names, and supported countries.
    """
    return MockLogisticsAPI.query_channels()


def query_destinations() -> dict:
    """Query all supported destination countries.

    Use this tool when the user asks which countries can be shipped to, or to look up a country code.

    Returns:
        List of supported countries with ISO codes and names.
    """
    return MockLogisticsAPI.query_destinations()


def query_currencies() -> dict:
    """Query all supported currencies for declarations and payments.

    Use this tool when the user needs to know which currencies are supported.

    Returns:
        List of supported currencies with codes and names.
    """
    return MockLogisticsAPI.query_currencies()
