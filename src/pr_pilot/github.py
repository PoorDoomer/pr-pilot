from __future__ import annotations

import httpx

from .models import ReviewResult


async def post_review_comments(
    *,
    token: str,
    repository: str,
    pull_number: int,
    commit_id: str,
    result: ReviewResult,
) -> int:
    if not result.comments:
        return 0

    url = f"https://api.github.com/repos/{repository}/pulls/{pull_number}/reviews"
    comments = [
        {
            "path": comment.path,
            "line": comment.line,
            "side": "RIGHT",
            "body": f"[{comment.category}/{comment.severity}] {comment.body}"
            + (f"\n\nSuggestion: {comment.suggestion}" if comment.suggestion else ""),
        }
        for comment in result.comments
    ]
    payload = {"commit_id": commit_id, "event": "COMMENT", "body": result.summary, "comments": comments}
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            json=payload,
        )
        response.raise_for_status()
    return len(comments)
