from banking_agent.agents.base import build_agent


async def service_agent(customer_id: str):
    return await build_agent(
        "service_server",
        "You handle address changes, cheque books and KYC updates.",
        customer_id,
    )