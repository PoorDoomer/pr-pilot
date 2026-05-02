# pr-pilot

`pr-pilot` reviews pull request diffs and produces targeted comments with a quality score.

It has two runtime shapes:

- GitHub Action: run it directly in any repository
- FastAPI webhook: receive `pull_request` events and review payloads

The default reviewer is deterministic and offline, which makes the demo reliable. The API key input is reserved for adding Anthropic/Claude-backed review later without changing the action interface.

## Screenshots

![pr-pilot API docs](screenshots/pr-pilot-api-docs.png)

![pr-pilot review output](screenshots/pr-pilot-api-review.png)

![test results](screenshots/test-results.png)

## GitHub Action usage

```yaml
- uses: PoorDoomer/pr-pilot@v1
  with:
    api_key: ${{ secrets.ANTHROPIC_KEY }}
    focus: security,performance,clean-code
```

## Local development

```bash
python -m pip install -e .[dev]
pytest
pr-pilot review --diff examples/sample.diff --focus security,performance,clean-code
uvicorn pr_pilot.webhook:app --reload
```
