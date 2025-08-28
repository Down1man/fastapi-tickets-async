from fastapi import FastAPI
from app.core.config import settings
from app.api.routes import auth, tickets

app = FastAPI(title=settings.APP_NAME)

@app.get("/healthz")
async def health():
    return {"status": "ok"}

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
