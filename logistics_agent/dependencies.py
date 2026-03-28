"""API client binding.

To switch from mock to real API, replace MockLogisticsAPI
with your real API client class that implements LogisticsAPI protocol.
"""

from .api_protocol import LogisticsAPI
from .mock.api import MockLogisticsAPI

api: type[LogisticsAPI] = MockLogisticsAPI
