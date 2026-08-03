"""
Main FastAPI Application — Entry point for AI Platform
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import get_settings
from app.api.router import api_router
from app.api.websocket import websocket_router
from app.storage.manager import StorageManager
from app.core.orchestrator import Orchestrator


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    logger.info("Starting %s v%s", settings.APP_NAME, settings.APP_VERSION)

    # Initialize storage connections
    storage = StorageManager(settings)
    await storage.connect()
    app.state.storage = storage

    # Initialize orchestrator
    orchestrator = Orchestrator(storage=storage, settings=settings)
    app.state.orchestrator = orchestrator

    logger.info("All services connected. Ready.")
    yield

    # Shutdown
    await orchestrator.close()
    await storage.disconnect()
    logger.info("Shutdown complete.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS — restrict to configured origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


# API Key authentication middleware
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    """Require X-API-Key header for all API endpoints."""
    # Skip auth for health, frontend, and WebSocket
    if request.url.path in ("/health", "/") or request.url.path.startswith("/ws") or request.url.path.startswith("/static"):
        return await call_next(request)

    # Skip auth if no API_KEY configured (development mode)
    if not settings.API_KEY:
        return await call_next(request)

    api_key = request.headers.get("X-API-Key")
    if api_key != settings.API_KEY:
        return __import__("fastapi.responses", fromlist=["JSONResponse"]).JSONResponse(
            status_code=401,
            content={"detail": "Invalid or missing API key"},
        )
    return await call_next(request)


# API Routes
app.include_router(api_router, prefix="/api")
app.include_router(websocket_router)

# Serve frontend static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/")
async def serve_frontend():
    """Serve the main HTML dashboard."""
    return FileResponse("frontend/index.html")


@app.get("/health")
async def health():
    return {"status": "ok", "version": settings.APP_VERSION}
