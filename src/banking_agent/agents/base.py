import sys
from datetime import date

from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
from langchain_mcp_adapters.client import MultiServerMCPClient

from banking_agent.llm.provider import get_llm


def _bind_customer(tool, customer_id: str) -> StructuredTool:
    """Hide customer_id from the LLM and fill it from the session."""
    schema = dict(tool.args_schema)
    schema["properties"] = {k: v for k, v in schema["properties"].items() if k != "customer_id"}
    schema["required"] = [k for k in schema.get("required", []) if k != "customer_id"]

    async def call(**kwargs):
        return await tool.ainvoke({**kwargs, "customer_id": customer_id})

    return StructuredTool(
        name=tool.name,
        description=tool.description,
        args_schema=schema,
        coroutine=call,
        handle_tool_error=True,
    )


async def build_agent(module: str, role: str, customer_id: str):
    client = MultiServerMCPClient({
        module: {
            "command": sys.executable,
            "args": ["-m", f"banking_agent.mcp_servers.{module}"],
            "transport": "stdio",
        }
    })
    tools = [_bind_customer(t, customer_id) for t in await client.get_tools()]
    prompt = (
        f"{role} Today is {date.today()}. Amounts are in INR. "
        "Use only tool results for facts. Ask if a required detail is missing."
    )
    return create_agent(get_llm(), tools, system_prompt=prompt)