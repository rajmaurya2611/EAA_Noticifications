"""EAA notices API: a small, read-only FastAPI service that serves AKTU
notice data (and its AI summary) out of Firebase, without ever exposing
Firebase credentials to a browser.

Deployed independently (e.g. on Render) from the main Scraper backend,
which keeps doing the actual scraping/OCR/summarization work.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from app.routes.notices import router as notices_router  # noqa: E402

app = FastAPI(title="EAA Notices API", version="1.0.0")

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "*").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(notices_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
