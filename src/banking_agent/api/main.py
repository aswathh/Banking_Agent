from fastapi import FastAPI

from banking_agent.api.routes import router

from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="Banking Agent")
app.include_router(router)

Instrumentator().instrument(app).expose(app)