"""Response shapes for the EAA notices API.

Mirrors what the existing AktuNoticesDashboard.tsx renders, minus pipeline
bookkeeping (claim tokens, leases, attempts, internal statuses) and the raw
OCR text -- a user who needs the full document opens the original PDF link.
"""
from __future__ import annotations

from pydantic import BaseModel, Field


class OcrInfo(BaseModel):
    page_count: int = 0
    char_count: int = 0


class AiSummary(BaseModel):
    status: str | None = None
    heading: str | None = None
    subheading: str | None = None
    summary: str | None = None
    category: str | None = None
    audience: str | None = None
    action_required: str | None = None
    important_dates: list[str] = Field(default_factory=list)
    key_points: list[str] = Field(default_factory=list)
    truncated: bool = False
    source_text_chars: int | None = None
    used_chars: int | None = None
    provider: str | None = None
    model: str | None = None
    generated_at: str | None = None
    error: str | None = None


class Notice(BaseModel):
    id: str
    title: str | None = None
    pdf_url: str | None = None
    posted_on: str | None = None
    ocr: OcrInfo = Field(default_factory=OcrInfo)
    summary: AiSummary | None = None


class NoticeListResponse(BaseModel):
    count: int
    items: list[Notice]
