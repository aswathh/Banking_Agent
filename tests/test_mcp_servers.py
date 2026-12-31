import pytest

from banking_agent.mcp_servers.accounts_server import get_balance


def test_balance_and_ownership():
    assert get_balance("C001", "AC1001")["balance"] == 52340.5
    with pytest.raises(ValueError):
        get_balance("C001", "AC1002")