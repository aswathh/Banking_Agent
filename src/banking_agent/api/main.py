from fastapi import FastAPI

from banking_agent.api.routes import router

app = FastAPI(title="Banking Agent")
app.include_router(router)