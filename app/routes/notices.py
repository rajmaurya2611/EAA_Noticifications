from __future__ import annotations

from fastapi import APIRouter, HTTPException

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
