from __future__ import annotations

import re

from .diff_parser import AddedLine, iter_added_lines
from .models import ReviewComment, ReviewResult

SECRET_RE = re.compile(
    r"(?i)\b(api[_-]?key|token|secret|password)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]"
)


def review_diff(diff_text: str, focus: list[str] | None = None) -> ReviewResult:
    focus_set = {item.strip().lower() for item in (focus or ["security", "performance", "clean-code"])}
    comments: list[ReviewComment] = []

    for line in iter_added_lines(diff_text):
        if "security" in focus_set:
            comments.extend(_security_comments(line))
        if "performance" in focus_set:
            comments.extend(_performance_comments(line))
        if "clean-code" in focus_set or "clean_code" in focus_set:
            comments.extend(_clean_code_comments(line))

    score = max(0, 100 - sum(_deduction(comment.severity) for comment in comments))
    if comments:
        summary = f"Found {len(comments)} issue(s). Score: {score}/100."
    else:
        summary = "No focused issues found. Score: 100/100."
    return ReviewResult(score=score, summary=summary, comments=comments)


def to_markdown(result: ReviewResult) -> str:
    lines = [f"## pr-pilot review", "", result.summary, ""]
    for comment in result.comments:
        lines.append(f"- `{comment.path}:{comment.line}` [{comment.category}/{comment.severity}] {comment.body}")
        if comment.suggestion:
            lines.append(f"  Suggestion: {comment.suggestion}")
    return "\n".join(lines).strip() + "\n"


def _security_comments(line: AddedLine) -> list[ReviewComment]:
    comments: list[ReviewComment] = []
    if SECRET_RE.search(line.content):
        comments.append(
            ReviewComment(
                path=line.path,
                line=line.line_number,
                category="security",
                severity="high",
                body="A hard-coded credential appears in the diff.",
                suggestion="Load secrets from GitHub Actions secrets or a vault-backed environment variable.",
            )
        )
    if "eval(" in line.content:
        comments.append(
            ReviewComment(
                path=line.path,
                line=line.line_number,
                category="security",
                severity="high",
                body="Dynamic eval on user-controlled data can lead to code execution.",
                suggestion="Use a parser, schema validation, or a fixed dispatch table instead.",
            )
        )
    if "shell=True" in line.content:
        comments.append(
            ReviewComment(
                path=line.path,
                line=line.line_number,
                category="security",
                severity="medium",
                body="Shell execution increases command-injection risk.",
                suggestion="Pass arguments as a list and keep shell expansion disabled.",
            )
        )
    return comments


def _performance_comments(line: AddedLine) -> list[ReviewComment]:
    if re.search(r"for\s+\w+\s+in\s+range\(len\(", line.content):
        return [
            ReviewComment(
                path=line.path,
                line=line.line_number,
                category="performance",
                severity="low",
                body="Index-based iteration is noisier and often slower than direct iteration.",
                suggestion="Use enumerate(...) when the index is needed, otherwise iterate over the collection.",
            )
        ]
    return []


def _clean_code_comments(line: AddedLine) -> list[ReviewComment]:
    comments: list[ReviewComment] = []
    if "TODO" in line.content or "FIXME" in line.content:
        comments.append(
            ReviewComment(
                path=line.path,
                line=line.line_number,
                category="clean-code",
                severity="low",
                body="A TODO entered the PR without ownership or tracking context.",
                suggestion="Link an issue or replace the TODO with a concrete follow-up task.",
            )
        )
    if re.search(r"\bprint\(", line.content):
        comments.append(
            ReviewComment(
                path=line.path,
                line=line.line_number,
                category="clean-code",
                severity="low",
                body="Debug printing in application code is easy to miss in production.",
                suggestion="Use structured logging with an appropriate level.",
            )
        )
    return comments


def _deduction(severity: str) -> int:
    return {"high": 25, "medium": 15, "low": 7}.get(severity, 5)
