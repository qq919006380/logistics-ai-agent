import copy
import os

os.environ.setdefault("GOOGLE_API_KEY", "test-key")

import pytest
from logistics_agent.mock import api as mock_api

_ORIGINAL_ORDERS = list(mock_api._MOCK_ORDERS)


@pytest.fixture(autouse=True)
def reset_mock_state():
    """Reset mock orders to original state before each test."""
    mock_api._MOCK_ORDERS.clear()
    mock_api._MOCK_ORDERS.extend(copy.deepcopy(_ORIGINAL_ORDERS))
    yield
