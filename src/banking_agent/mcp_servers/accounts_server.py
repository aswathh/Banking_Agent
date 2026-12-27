from mcp.server.fastmcp import FastMCP

from banking_agent.data import mock_bank

mcp = FastMCP("accounts")


@mcp.tool()
def list_accounts(customer_id: str) -> list[dict]:
    """List the customer's accounts with account ID and type."""
    return [
        {"account_id": account_id, "type": account["type"]}
        for account_id, account in mock_bank.ACCOUNTS.items()
        if account["customer_id"] == customer_id
    ]


@mcp.tool()
def get_balance(customer_id: str, account_id: str) -> dict:
    """Get the current balance of one of the customer's accounts."""
    balance = mock_bank.get_balance(customer_id, account_id)
    return {"account_id": account_id, "balance": balance, "currency": "INR"}


if __name__ == "__main__":
    mcp.run()  # stdio transport