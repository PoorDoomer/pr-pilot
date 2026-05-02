import hashlib
import hmac

from fastapi.testclient import TestClient

from pr_pilot.webhook import app, verify_signature


def test_health():
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_inline_review_endpoint():
    diff = """diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -1 +1,2 @@
+password = "super-secret-value"
"""
    response = TestClient(app).post("/review", json={"diff": diff, "focus": ["security"]})

    assert response.status_code == 200
    assert response.json()["score"] == 75


def test_signature_verification():
    secret = "local"
    payload = b'{"ok": true}'
    signature = "sha256=" + hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()

    assert verify_signature(secret, payload, signature)
    assert not verify_signature(secret, payload, "sha256=bad")
