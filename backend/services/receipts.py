"""Single INR receipt to an unsigned draft. No journal writes."""
import json
import os
import re
import time
from contextlib import closing
from decimal import Decimal

import httpx
from fastapi import APIRouter, HTTPException, Request, UploadFile
from backend.database import journal

router = APIRouter()
MAX_BYTES = 4 * 1024 * 1024
SCHEMA = {"type": "object", "properties": {
    "merchant": {"type": "string", "description": "Store name only, omit addresses and personal details"},
    "currency": {"type": "string", "description": "ISO currency code. Rs or ₹ means INR. Leave absent if unclear."},
    "total": {"type": "number", "description": "Final grand total after taxes and discounts, never subtotal, cash tendered or change. Omit if ambiguous."}
}}


def draft(data):
    if not isinstance(data, dict) or data.get("currency") != "INR":
        raise HTTPException(422, "Could not verify INR. Enter the amount manually.")
    value = str(data.get("total"))
    if not re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,2})?", value) or Decimal(value) <= 0:
        raise HTTPException(422, "No clear positive total. Check the receipt and type the amount.")
    name = data.get("merchant")
    label = " ".join(name.split())[:80] if isinstance(name, str) else ""
    return dict(label=label or "Receipt", rupees=format(Decimal(value), ".2f"), day="unknown")


def extract(image, key):
    with httpx.Client(base_url="https://api.sarvam.ai/doc-ai/v1/job/",
                      headers={"api-subscription-key": key}, timeout=20) as client:
        response = client.post("extract", files={"file": ("receipt.png", image, "image/png")},
                               data={"schema": json.dumps(SCHEMA), "output_format": "json"})
        job = response.raise_for_status().json()["job_id"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,150}", job):
            raise ValueError()
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            state = client.get(job + "/status").raise_for_status().json()["status"]
            if state == "completed":
                return client.get(job + "/results").raise_for_status().json()["result"]
            if state not in ("pending", "queued", "running", "processing", "in_progress"):
                raise HTTPException(422, "Scan incomplete. Try a clearer receipt or type the total.")
            time.sleep(2)
        raise HTTPException(504, "Scan timed out. Check the receipt manually.")


@router.post("/receipt")
def receipt(request: Request, file: UploadFile):
    journal.require_action(request)
    with closing(journal.connect()) as db:
        if not journal.account(db, request):
            raise HTTPException(401, "Sign in to scan receipts.")
    image = file.file.read(MAX_BYTES + 1)
    if len(image) > MAX_BYTES:
        raise HTTPException(413, "Use a smaller image.")
    if not image.startswith(b"\x89PNG\r\n\x1a\n") or len(image) < 32:
        raise HTTPException(422, "Choose a valid receipt image.")
    key = os.getenv("SARVAM_API_KEY", "").strip()
    if not key:
        raise HTTPException(503, "Configure SARVAM_API_KEY or use the sample.")
    try:
        return draft(extract(image, key))
    except httpx.HTTPStatusError as exc:
        raise HTTPException(502, f"Document AI returned {exc.response.status_code}. Check access and credits.") from None
    except (httpx.HTTPError, ValueError, TypeError, KeyError):
        raise HTTPException(502, "Document AI could not return a readable result.") from None
