from __future__ import annotations

import hashlib
import hmac
import os

from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel

from .reviewer import review_diff

app = FastAPI(title="pr-pilot", version="0.1.0")


class InlineReviewRequest(BaseModel):
    diff: str
    focus: list[str] = ["security", "performance", "clean-code"]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/review")
def review(request: InlineReviewRequest):
    return review_diff(request.diff, request.focus)


@app.post("/webhook")
async def webhook(
    request: Request,
    x_github_event: str | None = Header(default=None),
    x_hub_signature_256: str | None = Header(default=None),
):
    payload = await request.body()
    secret = os.getenv("GITHUB_WEBHOOK_SECRET")
    if secret and not verify_signature(secret, payload, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid GitHub signature")
    if x_github_event != "pull_request":
        return {"status": "ignored", "event": x_github_event}

    body = await request.json()
    diff = body.get("diff") or body.get("pull_request", {}).get("diff")
    if not diff:
        raise HTTPException(status_code=202, detail="Pull request diff not included")
    result = review_diff(diff)
    return {"status": "reviewed", "result": result}


def verify_signature(secret: str, payload: bytes, signature: str | None) -> bool:
    if not signature or not signature.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
