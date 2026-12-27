from datetime import date

from mcp.server.fastmcp import FastMCP

from banking_agent.data import mock_bank

mcp = FastMCP("transactions")


@mcp.tool()
def get_transactions(customer_id: str, account_id: str, start: date, end: date) -> list[dict]:
    """Get transaction details for an account between two dates (YYYY-MM-DD)."""
    return mock_bank.get_transactions(customer_id, account_id, start, end)


@mcp.tool()
def request_statement(customer_id: str, account_id: str, start: date, end: date) -> dict:
    """Request an account statement for a date range."""
    mock_bank.get_transactions(customer_id, account_id, start, end)  # ownership check
    return mock_bank.create_service_request(
        customer_id, "statement", f"{account_id}: {start} to {end}"
    )


if __name__ == "__main__":
    mcp.run()