"""MINDTRACE AI - FastAPI application entrypoint.

Run from the backend/ folder:
    uvicorn app.main:app --reload --port 8000
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import VERSION, router
from app.database.db import init_db
from app.ml.model_registry import registry
from app.services.entities import load_spacy
from app.utils.config import CORS_ORIGINS

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("mindtrace")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    registry.load()
    load_spacy()
    log.info("Model status: %s", registry.status)
    yield


app = FastAPI(
    title="MINDTRACE AI",
    description="Explainable communication intelligence: persuasion & manipulation analysis.",
    version=VERSION,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception) -> JSONResponse:
    if request.method == "OPTIONS":
        return JSONResponse(status_code=200, content={})
    log.exception("Unhandled error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal analysis error. Please try again."})


@app.get("/")
def root() -> dict:
    return {"name": "MINDTRACE AI", "version": VERSION, "docs": "/docs", "health": "/api/health"}
