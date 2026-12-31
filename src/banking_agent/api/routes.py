from fastapi import APIRouter
from pydantic import BaseModel

from banking_agent.agents.coordinator import build_coordinator, chat
from banking_agent.memory.session_store import SessionStore

router = APIRouter()
store = SessionStore()
coordinators = {}

CUSTOMER_ID = "C001"  # temporary: Day 9 takes this from login


class ChatRequest(BaseModel):
    session_id: str
    message: str


@router.post("/chat")
async def chat_endpoint(body: ChatRequest):
    key = (CUSTOMER_ID, body.session_id)
    if key not in coordinators:
        coordinators[key] = await build_coordinator(CUSTOMER_ID, body.session_id, store)
    reply = await chat(coordinators[key], store, CUSTOMER_ID, body.session_id, body.message)
    return {"reply": reply}