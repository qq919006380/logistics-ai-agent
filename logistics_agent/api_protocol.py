"""Protocol defining the logistics API interface.

Swap implementations by changing the import in dependencies.py.
"""

from typing import Protocol, Optional


class LogisticsAPI(Protocol):
    @staticmethod
    def create_order(channel_id: str, customer_number: str, country_code: str,
                     consignee_name: str, consignee_address: str, consignee_city: str,
                     consignee_zipcode: str, consignee_province: str, pieces: int,
                     weight: float, items: Optional[list[dict]] = None,
                     is_battery: int = 0, is_magnet: int = 0,
                     is_liquid: int = 0, is_powder: int = 0) -> dict: ...

    @staticmethod
    def query_orders(page: int = 1, limit: int = 10,
                     customer_number: Optional[str] = None,
                     waybill_number: Optional[str] = None) -> dict: ...

    @staticmethod
    def delete_order(customer_number: Optional[str] = None,
                     waybill_number: Optional[str] = None,
                     system_number: Optional[str] = None) -> dict: ...

    @staticmethod
    def get_waybill_number(customer_numbers: list[str]) -> dict: ...

    @staticmethod
    def track_shipment(waybill_numbers: Optional[list[str]] = None,
                       system_numbers: Optional[list[str]] = None,
                       customer_numbers: Optional[list[str]] = None) -> dict: ...

    @staticmethod
    def estimate_shipping_cost(channel_id: str, country_code: str, weight: float,
                               pieces: int = 1, length: float = 0,
                               width: float = 0, height: float = 0) -> dict: ...

    @staticmethod
    def query_channels() -> dict: ...

    @staticmethod
    def query_destinations() -> dict: ...

    @staticmethod
    def query_currencies() -> dict: ...
