from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class AddedLine:
    path: str
    line_number: int
    content: str


HUNK_RE = re.compile(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def iter_added_lines(diff_text: str) -> list[AddedLine]:
    current_path = ""
    new_line_number = 0
    additions: list[AddedLine] = []

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("+++ b/"):
            current_path = raw_line.removeprefix("+++ b/")
            continue
        if raw_line.startswith("+++ "):
            current_path = raw_line.removeprefix("+++ ")
            continue
        hunk = HUNK_RE.match(raw_line)
        if hunk:
            new_line_number = int(hunk.group(1))
            continue
        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            additions.append(AddedLine(current_path, new_line_number, raw_line[1:]))
            new_line_number += 1
        elif raw_line.startswith("-") and not raw_line.startswith("---"):
            continue
        elif current_path:
            new_line_number += 1

    return additions
