from pathlib import Path

from typer.testing import CliRunner

from pr_pilot.cli import app
from pr_pilot.reviewer import review_diff


ROOT = Path(__file__).resolve().parents[1]


def test_review_diff_finds_focused_issues():
    result = review_diff((ROOT / "examples" / "sample.diff").read_text(encoding="utf-8"))

    assert result.score < 100
    assert {comment.category for comment in result.comments} >= {"security", "performance", "clean-code"}
    assert any("hard-coded credential" in comment.body for comment in result.comments)


def test_cli_outputs_json():
    result = CliRunner().invoke(
        app,
        ["review", "--diff", str(ROOT / "examples" / "sample.diff"), "--format", "json"],
    )

    assert result.exit_code == 0, result.output
    assert '"score"' in result.output
    assert '"comments"' in result.output
