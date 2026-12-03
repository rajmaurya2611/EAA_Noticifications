"""Transforms raw Firebase documents into the public Notice shape."""
from __future__ import annotations

from datetime import datetime

from app.schemas import AiSummary, Notice, OcrInfo


def is_ready(doc: dict) -> bool:
    """Only show notices whose OCR extraction actually finished -- a
    half-downloaded/claimed record has nothing worth displaying yet.
    """
    return doc.get("status") == "completed" and isinstance(doc.get("ocr"), dict)


def to_notice(doc_id: str, doc: dict) -> Notice:
    ocr = doc.get("ocr") or {}
    raw_summary = (doc.get("derived") or {}).get("ai_summary")
    summary = AiSummary(**raw_summary) if isinstance(raw_summary, dict) else None
    return Notice(
        id=doc_id,
        title=doc.get("title"),
        pdf_url=doc.get("pdf_url"),
        posted_on=doc.get("posted_on"),
        ocr=OcrInfo(
            page_count=ocr.get("page_count") or 0,
            char_count=ocr.get("char_count") or 0,
        ),
        summary=summary,
    )


def _parse_ts(value: str | None) -> float:
    if not value:
        return 0.0
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0.0


def sort_most_recent(notices: list[Notice]) -> list[Notice]:
    return sorted(notices, key=lambda n: _parse_ts(n.posted_on), reverse=True)
