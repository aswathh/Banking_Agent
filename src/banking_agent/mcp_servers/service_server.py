from mcp.server.fastmcp import FastMCP

from banking_agent.data import mock_bank

mcp = FastMCP("service")


@mcp.tool()
def change_address(customer_id: str, new_address: str) -> dict:
    """Submit a change of address request."""
    return mock_bank.create_service_request(customer_id, "change_of_address", new_address)


@mcp.tool()
def request_cheque_book(customer_id: str) -> dict:
    """Request a new cheque book."""
    return mock_bank.create_service_request(customer_id, "cheque_book")


@mcp.tool()
def update_kyc(customer_id: str, document_type: str) -> dict:
    """Submit a KYC update request with the type of document being provided."""
    return mock_bank.create_service_request(customer_id, "kyc_update", document_type)


if __name__ == "__main__":
    mcp.run()