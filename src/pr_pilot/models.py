from __future__ import annotations

from pydantic import BaseModel, Field


class ReviewComment(BaseModel):
    path: str
    line: int
    category: str
    severity: str
    body: str
    suggestion: str | None = None


class ReviewResult(BaseModel):
    score: int = Field(ge=0, le=100)
    summary: str
    comments: list[ReviewComment]
