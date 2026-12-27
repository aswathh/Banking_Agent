import pytest

from banking_agent.data import mock_bank


def test_own_balance():
    assert mock_bank.get_balance("C001", "AC1001") == 52340.50


def test_other_customers_account_is_blocked():
    with pytest.raises(ValueError):
        mock_bank.get_balance("C001", "AC1002")