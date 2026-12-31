from fastapi import APIRouter
from pydantic import BaseModel

from banking_agent.agents.coordinator import build_coordinator, chat
from banking_agent.memory.session_store import SessionStore

from fastapi import Depends

from banking_agent.auth.authentication import current_customer, login 

router = APIRouter()
store = SessionStore()
coordinators = {}
class ChatRequest(BaseModel):
    session_id: str
    message: str



class LoginRequest(BaseModel):
    customer_id: str
    password: str


@router.post("/login")
def login_endpoint(body: LoginRequest):
    return {"token": login(body.customer_id, body.password)}


@router.post("/chat")
async def chat_endpoint(body: ChatRequest, customer_id: str = Depends(current_customer)):
    key = (customer_id, body.session_id)
    if key not in coordinators:
        coordinators[key] = await build_coordinator(customer_id, body.session_id, store)
    reply = await chat(coordinators[key], store, customer_id, body.session_id, body.message)
    return {"reply": reply}