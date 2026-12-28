import asyncio

from langchain.agents import create_agent
from langchain_core.tools import StructuredTool

from banking_agent.agents.accounts import accounts_agent
from banking_agent.agents.service import service_agent
from banking_agent.agents.transaction import transaction_agent
from banking_agent.llm.provider import get_llm

PROMPT = """You are the coordinator of a bank's chat assistant.
Route each request to the right specialist and never invent banking data.
Specialists cannot see this chat, so include all needed details in your request.
If a request needs more than one specialist, call each of them.
Politely decline anything unrelated to banking."""


def _as_tool(name: str, description: str, agent) -> StructuredTool:
    async def ask(request: str) -> str:
        result = await agent.ainvoke({"messages": [("user", request)]})
        return result["messages"][-1].content

    return StructuredTool.from_function(coroutine=ask, name=name, description=description)


async def build_coordinator(customer_id: str):
    tools = [
        _as_tool("ask_accounts", "Account list and balance enquiries.",
                 await accounts_agent(customer_id)),
        _as_tool("ask_transactions", "Transaction details and statement requests.",
                 await transaction_agent(customer_id)),
        _as_tool("ask_service", "Address change, cheque book and KYC update.",
                 await service_agent(customer_id)),
    ]
    return create_agent(get_llm(), tools, system_prompt=PROMPT)


async def main():
    coordinator = await build_coordinator("C001")
    messages = []
    while (text := input("\nYou: ").strip()) not in ("", "exit"):
        start = len(messages)
        messages.append(("user", text))
        result = await coordinator.ainvoke({"messages": messages})
        messages = result["messages"]
        for message in messages[start:]:
            for call in getattr(message, "tool_calls", []):
                print(f"  [routed to {call['name']}]")
        print("Bot:", messages[-1].content)


if __name__ == "__main__":
    asyncio.run(main())