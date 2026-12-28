import asyncio

from banking_agent.agents.accounts import accounts_agent
from banking_agent.agents.service import service_agent
from banking_agent.agents.transaction import transaction_agent


async def main():
    cases = [
        (accounts_agent, "What is my balance?"),
        (transaction_agent, "Show transactions for AC1001 in December 2026."),
        (service_agent, "I need a new cheque book."),
    ]
    for factory, question in cases:
        agent = await factory("C001")
        result = await agent.ainvoke({"messages": [("user", question)]})
        print(question, "->", result["messages"][-1].content, "\n")


asyncio.run(main())