from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from .cli import _parse_focus
from .reviewer import review_diff, to_markdown


def main() -> int:
    focus = _parse_focus(os.getenv("INPUT_FOCUS", "security,performance,clean-code"))
    diff_path = os.getenv("INPUT_DIFF_FILE")
    if diff_path:
        diff_text = Path(diff_path).read_text(encoding="utf-8")
    else:
        diff_text = _git_diff()

    result = review_diff(diff_text, focus)
    print(to_markdown(result))
    summary_path = os.getenv("GITHUB_STEP_SUMMARY")
    if summary_path:
        Path(summary_path).write_text(to_markdown(result), encoding="utf-8")
    return 1 if result.score < int(os.getenv("INPUT_MIN_SCORE", "0")) else 0


def _git_diff() -> str:
    base_ref = os.getenv("GITHUB_BASE_REF")
    if base_ref:
        command = ["git", "diff", f"origin/{base_ref}...HEAD"]
    else:
        command = ["git", "diff", "HEAD~1", "HEAD"]
    completed = subprocess.run(command, check=False, text=True, capture_output=True)
    if completed.returncode != 0:
        print(completed.stderr, file=sys.stderr)
        return ""
    return completed.stdout


if __name__ == "__main__":
    raise SystemExit(main())
