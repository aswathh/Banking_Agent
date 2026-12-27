import asyncio
import sys

from langchain_mcp_adapters.client import MultiServerMCPClient


async def main():
    client = MultiServerMCPClient({
        "accounts": {
            "command": sys.executable,
            "args": ["-m", "banking_agent.mcp_servers.accounts_server"],
            "transport": "stdio",
        }
    })
    tools = {tool.name: tool for tool in await client.get_tools()}
    print(list(tools))
    print(await tools["list_accounts"].ainvoke({"customer_id": "C001"}))
    print(await tools["get_balance"].ainvoke({"customer_id": "C001", "account_id": "AC1001"}))


asyncio.run(main())