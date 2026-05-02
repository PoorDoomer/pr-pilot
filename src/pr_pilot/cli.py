from __future__ import annotations

import json
from pathlib import Path

import typer

from .reviewer import review_diff, to_markdown

app = typer.Typer(help="Review pull request diffs.")


@app.callback()
def main() -> None:
    """Review pull requests from the command line."""


@app.command()
def review(
    diff: Path = typer.Option(..., "--diff", help="Unified diff file to review."),
    focus: str = typer.Option("security,performance,clean-code", "--focus", help="Comma-separated focus areas."),
    output_format: str = typer.Option("markdown", "--format", help="markdown or json."),
) -> None:
    result = review_diff(diff.read_text(encoding="utf-8"), _parse_focus(focus))
    if output_format == "json":
        typer.echo(result.model_dump_json(indent=2))
    else:
        typer.echo(to_markdown(result))


def _parse_focus(raw: str) -> list[str]:
    return [item.strip() for item in raw.split(",") if item.strip()]
