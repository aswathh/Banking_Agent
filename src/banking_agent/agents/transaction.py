from banking_agent.agents.base import build_agent


async def transaction_agent(customer_id: str):
    return await build_agent(
        "transactions_server",
        "You handle transaction details and statement requests.",
        customer_id,
    )