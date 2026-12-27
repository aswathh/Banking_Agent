import asyncio
import sys

from langchain_mcp_adapters.client import MultiServerMCPClient


def server(module: str) -> dict:
    return {
        "command": sys.executable,
        "args": ["-m", f"banking_agent.mcp_servers.{module}"],
        "transport": "stdio",
    }
async def main():
    client = MultiServerMCPClient({
        "transactions": server("transactions_server"),
        "service": server("service_server"),
    })
    tools = {tool.name: tool for tool in await client.get_tools()}
    print(list(tools))
    print(await tools["get_transactions"].ainvoke({
        "customer_id": "C001", "account_id": "AC1001",
        "start": "2026-12-01", "end": "2026-12-31",
    }))
    print(await tools["request_cheque_book"].ainvoke({"customer_id": "C001"}))


asyncio.run(main())