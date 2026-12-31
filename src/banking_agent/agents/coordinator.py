import asyncio

from langchain.agents import create_agent
from langchain_core.tools import StructuredTool

from banking_agent.agents.accounts import accounts_agent
from banking_agent.agents.service import service_agent
from banking_agent.agents.transaction import transaction_agent
from banking_agent.llm.provider import get_llm
from banking_agent.memory.session_store import SessionStore
from banking_agent.auth.authorisation import is_allowed
from banking_agent.guardrails.pii_redaction import redact
from langfuse import propagate_attributes
from langfuse.langchain import CallbackHandler

from banking_agent.observability import tracing  # sets up Langfuse

PROMPT = """You are the coordinator of a bank's chat assistant.
Route each request to the right specialist and never invent banking data.
Specialists cannot see this chat, so include all needed details in your request.
If a request needs more than one specialist, call each of them.
Politely decline anything unrelated to banking.Only offer actions that your available tools support.
If no tool covers a request, say it isn't available for this user and ask no follow-up questions.
Never say you are forwarding a request. Call the tool first, then report its result, including the request ID."""


def _as_tool(name, description, agent, store, customer_id, session_id):
    async def ask(request: str) -> str:
        shared = store.get_state(customer_id, session_id)
        if shared:
            notes = "\n".join(f"{k}: {v}" for k, v in shared.items())
            request += f"\n\nEarlier results (background, may be outdated):\n{notes}"
        result = await agent.ainvoke({"messages": [("user", request)]})
        answer = result["messages"][-1].content
        store.set_state(customer_id, session_id, name, answer)
        return answer

    return StructuredTool.from_function(coroutine=ask, name=name, description=description)


async def build_coordinator(customer_id, session_id, store):
    specialists = [
        ("ask_accounts", "Account list and balance enquiries.", accounts_agent),
        ("ask_transactions", "Transaction details and statement requests.", transaction_agent),
        ("ask_service", "Address change, cheque book and KYC update.", service_agent),
    ]
    tools = [
            _as_tool(name, desc, await factory(customer_id), store, customer_id, session_id)
            for name, desc, factory in specialists
            if is_allowed(customer_id, name)
    ]
    prompt = PROMPT
    missing = [desc for name, desc, _ in specialists if not is_allowed(customer_id, name)]
    if missing:
        prompt += "\nNot available to this customer: " + " ".join(missing) + " Say so plainly."
    return create_agent(get_llm(), tools, system_prompt=prompt)
   



async def chat(coordinator, store, customer_id, session_id, text):
    text = redact(text)
    messages = store.history(customer_id, session_id) + [("user", text)]
    with propagate_attributes(user_id=customer_id, session_id=session_id):
        result = await coordinator.ainvoke(
            {"messages": messages}, config={"callbacks": [CallbackHandler()]})
    answer = redact(result["messages"][-1].content)
    store.add_message(customer_id, session_id, "user", text)
    store.add_message(customer_id, session_id, "assistant", answer)
    return answer


async def main():
    customer_id, session_id, store = "C001", "demo", SessionStore()
    coordinator = await build_coordinator(customer_id, session_id, store)
    while (text := input("\nYou: ").strip()) not in ("", "exit"):
        print("Bot:", await chat(coordinator, store, customer_id, session_id, text))


if __name__ == "__main__":
    asyncio.run(main())