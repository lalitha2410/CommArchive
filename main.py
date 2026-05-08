from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import logs, search, health
from app.core.database import connect_db, disconnect_db

app = FastAPI(
    title="CommArchive",
    description="Multi-channel communication log archiver mimicking enterprise compliance workflows.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    await connect_db()

@app.on_event("shutdown")
async def shutdown():
    await disconnect_db()

app.include_router(health.router, tags=["Health"])
app.include_router(logs.router, prefix="/logs", tags=["Communication Logs"])
app.include_router(search.router, prefix="/search", tags=["Search"])
