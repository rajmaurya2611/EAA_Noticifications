"""Read-only Firebase Realtime Database access for the EAA notices API.

This service only ever reads the `version12/AKTU/circulars/documents` tree
that the main Scraper backend writes to -- no claims, no transactions, no
writes. Credentials are provided either as a local file path (dev, or a
Render "Secret File") or as the raw JSON pasted into an env var (Render env
var, since Render's filesystem is otherwise ephemeral).
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, db

APP_NAME = os.getenv("FIREBASE_APP_NAME", "eaa-notices-reader").strip()
COLLECTION = os.getenv(
    "FIREBASE_COLLECTION_PATH", "version12/AKTU/circulars/documents"
).strip().strip("/")


def _load_credentials() -> credentials.Certificate:
    inline_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "").strip()
    if inline_json:
        return credentials.Certificate(json.loads(inline_json))
    path = os.getenv("FIREBASE_SERVICE_ACCOUNT_PATH", "").strip()
    if not path:
        raise RuntimeError(
            "Set FIREBASE_SERVICE_ACCOUNT_JSON (paste the whole service-account "
            "JSON as one env var, e.g. on Render) or FIREBASE_SERVICE_ACCOUNT_PATH "
            "(a local file path, or a Render Secret File path)."
        )
    service_account = Path(path).expanduser()
    if not service_account.is_file():
        raise FileNotFoundError(f"Firebase service-account file not found: {service_account}")
    return credentials.Certificate(str(service_account))


@lru_cache(maxsize=1)
def _firebase_app():
    database_url = os.getenv("FIREBASE_DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError("FIREBASE_DATABASE_URL is required")
    try:
        return firebase_admin.get_app(APP_NAME)
    except ValueError:
        return firebase_admin.initialize_app(
            _load_credentials(), {"databaseURL": database_url}, name=APP_NAME,
        )


def _collection_ref():
    return db.reference(COLLECTION, app=_firebase_app())


def fetch_all_documents() -> dict[str, dict]:
    payload = _collection_ref().get()
    if not isinstance(payload, dict):
        return {}
    return {doc_id: doc for doc_id, doc in payload.items() if isinstance(doc, dict)}


def fetch_document(doc_id: str) -> dict | None:
    result = _collection_ref().child(doc_id).get()
    return result if isinstance(result, dict) else None
