from __future__ import annotations

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app import firebase_client as fb
from app.schemas import Notice, NoticeListResponse
from app.service import is_ready, sort_most_recent, to_notice

router = APIRouter(prefix="/api/v1/notices", tags=["notices"])


@router.get("", response_model=NoticeListResponse)
def list_notices() -> NoticeListResponse:
    docs = fb.fetch_all_documents()
    notices = [
        to_notice(doc_id, doc) for doc_id, doc in docs.items() if is_ready(doc)
    ]
    notices = sort_most_recent(notices)
    return NoticeListResponse(count=len(notices), items=notices)


@router.get("/{doc_id}", response_model=Notice)
def get_notice(doc_id: str) -> Notice:
    doc = fb.fetch_document(doc_id)
    if not doc or not is_ready(doc):
        raise HTTPException(status_code=404, detail="Notice not found")
    return to_notice(doc_id, doc)


@router.get("/{doc_id}/pdf")
def get_notice_pdf(doc_id: str) -> Response:
    """Streams the notice's original PDF through our own HTTPS origin.

    AKTU's file server is plain HTTP, so browsers refuse to load it
    directly inside an <iframe> on our HTTPS site (mixed content). This
    is a stateless pass-through -- the bytes are fetched per request and
    forwarded straight through; nothing is persisted here or in Firebase.
    """
    doc = fb.fetch_document(doc_id)
    if not doc or not is_ready(doc):
        raise HTTPException(status_code=404, detail="Notice not found")
    notice = to_notice(doc_id, doc)
    if not notice.pdf_url:
        raise HTTPException(status_code=404, detail="No PDF available for this notice")

    try:
        upstream = httpx.get(notice.pdf_url, timeout=20.0, follow_redirects=True)
        upstream.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Could not fetch original PDF: {exc}") from exc

    return Response(
        content=upstream.content,
        media_type="application/pdf",
        headers={"Content-Disposition": "inline; filename=notice.pdf"},
    )
