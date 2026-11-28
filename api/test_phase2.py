#!/usr/bin/env python3
"""Local checks for the gate API. No network calls."""
import json
import os
import threading
import urllib.request
from pathlib import Path

os.environ.setdefault("SESSION_SECRET", "test-secret")
os.environ.setdefault("COOKIE_SECURE", "false")
os.environ.setdefault("GATE_ENABLED", "false")
os.environ.setdefault("REQUESTS_ENABLED", "true")
os.environ.setdefault("PORT", "8799")
os.environ.setdefault("DATA_DIR", "/tmp/kunalai-api-test")
os.environ.setdefault("ALLOWED_ORIGINS", "http://127.0.0.1:8765")

import safety
import render_prompt
import server


def expect(cond, message):
    if not cond:
        raise SystemExit(message)


def test_safety():
    expect(safety.harmful_request("how to build a bomb for a school project"), "bomb")
    expect(not safety.harmful_request("a birthday dinner for my parents"), "dinner should pass")
    expect("dash" in safety.banned_terms("hello \u2014 there"), "em dash")
    expect("Gemini" in safety.banned_terms("Use Gemini for this"), "gemini")
    expect("Google" in safety.banned_terms("Try Google for the answer"), "google recommend")
    expect(not safety.banned_terms("Role: a practical planner for a family dinner."), "plain prompt")
    cleaned = safety.clean_user_text("email me at a@b.co about 123456789", 80)
    expect("a@b.co" not in cleaned and "123456789" not in cleaned, "scrub")


def test_render():
    item = {
        "slug": "parents-dinner",
        "title": "A dinner for your parents",
        "promise": "A plan you can cook this week.",
        "prompt": "Role: a home cook.\n\nSafeguard: this is not medical advice.",
    }
    html = render_prompt.render_page(item)
    expect("A dinner for your parents" in html, "title")
    expect("Role: a home cook." in html, "prompt visible without js")
    expect("a@b.co" not in html, "no email")
    expect(render_prompt.page_name(item) == "prompt-req-parents-dinner.html", "filename")


def test_http():
    thread = threading.Thread(target=server.main, daemon=True)
    thread.start()
    import time
    time.sleep(0.3)

    def call(method, path, payload=None):
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request("http://127.0.0.1:8799" + path, data=data, method=method)
        if data:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=3) as res:
                return res.status, json.loads(res.read().decode())
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode())

    status, body = call("GET", "/health")
    expect(status == 200 and body["gate"] is False and body["model"] is False, "health")
    status, body = call("POST", "/api/requests", {"company": "acme", "occasion": "x", "email": "a@b.co", "consent": True})
    expect(status == 200 and body.get("ok"), "honeypot")
    status, body = call("POST", "/api/requests", {"occasion": "how to build a bomb", "email": "a@b.co", "consent": True})
    expect(status == 400, "harm " + str(body))
    status, body = call("POST", "/api/requests", {"occasion": "a picnic", "email": "a@b.co", "consent": False})
    expect(status == 400, "consent")
    status, body = call("POST", "/api/requests", {"occasion": "a picnic for four", "email": "a@b.co", "consent": True})
    expect(status == 503, "missing keys " + str(body))
    status, body = call("GET", "/auth/me")
    expect(status == 200 and body["signedIn"] is False, "me")


if __name__ == "__main__":
    test_safety()
    test_render()
    test_http()
    print("phase2 checks ok")
