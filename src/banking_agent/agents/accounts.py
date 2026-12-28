from banking_agent.agents.base import build_agent


async def accounts_agent(customer_id: str):
    return await build_agent(
        "accounts_server",
        "You handle balance enquiries. Look up account IDs yourself.",
        customer_id,
    )