#!/usr/bin/env python3
"""Small API for kunalai.in: LinkedIn sign-in and prompt requests.

Designed for one Ubuntu box (Lightsail, Mumbai) behind Caddy.
Reads secrets from the environment. If a key is missing, that route
says so and does no work. GATE_ENABLED and REQUESTS_ENABLED default off.
"""
import base64
import hashlib
import hmac
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import safety
import render_prompt

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent


def load_env():
    path = HERE / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env()


def env(name, default=""):
    return os.environ.get(name, default).strip()


def flag(name):
    return env(name, "false").lower() in ("1", "true", "yes", "on")


def data_dir():
    path = Path(env("DATA_DIR", str(HERE / "var")))
    path.mkdir(parents=True, exist_ok=True)
    return path


def secret():
    return env("SESSION_SECRET")


def b64(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def b64d(text):
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + pad)


def sign(payload):
    body = b64(json.dumps(payload, separators=(",", ":")).encode())
    mac = hmac.new(secret().encode(), body.encode(), hashlib.sha256).hexdigest()
    return body + "." + mac


def unsign(token, max_age):
    if not token or "." not in token or not secret():
        return None
    body, mac = token.split(".", 1)
    expect = hmac.new(secret().encode(), body.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expect, mac):
        return None
    try:
        payload = json.loads(b64d(body))
    except Exception:
        return None
    if payload.get("exp", 0) < time.time():
        return None
    if max_age and payload.get("iat", 0) < time.time() - max_age:
        return None
    return payload


def cookie_header(name, value, max_age):
    secure = env("COOKIE_SECURE", "true").lower() != "false"
    parts = [f"{name}={value}", "Path=/", "HttpOnly", f"Max-Age={max_age}", "SameSite=None" if secure else "SameSite=Lax"]
    if secure:
        parts.append("Secure")
    return "; ".join(parts)


def clear_cookie(name):
    return cookie_header(name, "", 0)


def read_cookie(header, name):
    if not header:
        return ""
    for bit in header.split(";"):
        bit = bit.strip()
        if bit.startswith(name + "="):
            return bit.split("=", 1)[1]
    return ""


def allowed_origins():
    raw = env("ALLOWED_ORIGINS", "https://kunalai.in,http://127.0.0.1:8765,http://localhost:8765")
    return [item.strip() for item in raw.split(",") if item.strip()]


def safe_return(url):
    if not url:
        return "https://kunalai.in/"
    parsed = urllib.parse.urlparse(url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    if origin in allowed_origins() and parsed.scheme in ("https", "http"):
        return url
    return "https://kunalai.in/"


SYSTEM = """You write one reusable prompt for kunalai.in, a library of practical prompts for real life, work and family.
Return JSON only, with keys title, promise, prompt.
The prompt field must use these labelled parts, in this order, separated by blank lines:
Role:
Context:
Constraints:
Output format:
Clarifying questions:
Safeguard:
Rules:
- Ask up to three clarifying questions when details are missing.
- The safeguard must tell the reader not to paste passwords, OTPs or account numbers when money is involved, and to see a professional for medical, legal or financial decisions when those topics come up. For anything involving a child, keep a parent in the loop and do not ask for school IDs or other children's names.
- Do not use em dashes or en dashes. Use commas, periods or parentheses.
- Do not mention Gemini. Do not recommend Google, Google Gemini or Bard. Say "any AI chat" if you need to name a tool.
- Do not mention CMO, Times Network, ImagiNXT or "22 years".
- Do not include the requester's email, phone number or private names. Write a prompt other people can reuse.
- No hype and no invented statistics.
"""


def llm(occasion, details):
    user = "Occasion: " + occasion + "\nDetails: " + (details or "None given.")
    if env("OPENAI_API_KEY"):
        return llm_openai(user)
    if env("ANTHROPIC_API_KEY"):
        return llm_anthropic(user)
    raise RuntimeError("no model key")


def llm_openai(user):
    body = json.dumps({
        "model": env("OPENAI_MODEL", "gpt-4o-mini"),
        "temperature": 0.4,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user},
        ],
    }).encode()
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=body,
        headers={"Authorization": "Bearer " + env("OPENAI_API_KEY"), "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as res:
        data = json.loads(res.read().decode())
    return json.loads(data["choices"][0]["message"]["content"])


def llm_anthropic(user):
    body = json.dumps({
        "model": env("ANTHROPIC_MODEL", "claude-sonnet-4-5"),
        "max_tokens": 1200,
        "system": SYSTEM,
        "messages": [{"role": "user", "content": user + "\nReply with JSON only."}],
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=body,
        headers={
            "x-api-key": env("ANTHROPIC_API_KEY"),
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as res:
        data = json.loads(res.read().decode())
    text = "".join(block.get("text", "") for block in data.get("content", []) if block.get("type") == "text")
    text = re.sub(r"^```json\s*|\s*```$", "", text.strip())
    return json.loads(text)


def github_request(method, url, payload=None):
    token = env("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("no github token")
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "kunalai-api",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=30) as res:
        raw = res.read().decode()
        return json.loads(raw) if raw else {}


def github_commit(files):
    """Commit several repo-root paths in one commit on the configured branch."""
    repo = env("GITHUB_REPO", "kunalaistocks-ops/kunalai-site")
    branch = env("GITHUB_BRANCH", "main")
    base = "https://api.github.com/repos/" + repo
    ref = github_request("GET", base + "/git/ref/heads/" + branch)
    commit_sha = ref["object"]["sha"]
    commit = github_request("GET", base + "/git/commits/" + commit_sha)
    tree_sha = commit["tree"]["sha"]
    new_tree = []
    for path, content in files.items():
        blob = github_request("POST", base + "/git/blobs", {"content": content, "encoding": "utf-8"})
        new_tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    tree = github_request("POST", base + "/git/trees", {"base_tree": tree_sha, "tree": new_tree})
    message = "Add a requested prompt"
    made = github_request("POST", base + "/git/commits", {
        "message": message,
        "tree": tree["sha"],
        "parents": [commit_sha],
    })
    github_request("PATCH", base + "/git/refs/heads/" + branch, {"sha": made["sha"]})
    return made["sha"]


def github_json(path):
    repo = env("GITHUB_REPO", "kunalaistocks-ops/kunalai-site")
    branch = env("GITHUB_BRANCH", "main")
    url = "https://api.github.com/repos/" + repo + "/contents/" + path + "?ref=" + urllib.parse.quote(branch)
    try:
        data = github_request("GET", url)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return []
        raise
    text = base64.b64decode(data["content"]).decode()
    return json.loads(text or "[]")


def send_mail(to, subject, body):
    key = env("RESEND_API_KEY")
    if not key:
        raise RuntimeError("no resend key")
    payload = {
        "from": env("MAIL_FROM", "kunalai.in <prompts@kunalai.in>"),
        "to": [to],
        "reply_to": env("MAIL_REPLY_TO", "kunalai.in@gmail.com"),
        "subject": subject,
        "text": body,
    }
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.loads(res.read().decode() or "{}")


def rates():
    path = data_dir() / "rates.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {"ip": {}, "email": {}}


def save_rates(data):
    (data_dir() / "rates.json").write_text(json.dumps(data), encoding="utf-8")


def limited(ip, email):
    now = time.time()
    data = rates()
    ips = [t for t in data["ip"].get(ip, []) if now - t < 3600]
    emails = [t for t in data["email"].get(email, []) if now - t < 86400]
    if len(ips) >= 8 or len(emails) >= 3:
        return True
    ips.append(now)
    emails.append(now)
    data["ip"][ip] = ips[-20:]
    data["email"][email] = emails[-10:]
    save_rates(data)
    return False


def log_request(record):
    path = data_dir() / "requests.jsonl"
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def valid_email(value):
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value or ""))


class Handler(BaseHTTPRequestHandler):
    server_version = "kunalai-api"

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))

    def origin(self):
        origin = self.headers.get("Origin", "")
        if origin in allowed_origins():
            return origin
        return ""

    def send_json(self, code, payload, cookies=None):
        raw = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        origin = self.origin()
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Vary", "Origin")
        for cookie in cookies or []:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(raw)

    def send_html(self, code, html, cookies=None):
        raw = html.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        for cookie in cookies or []:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(raw)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length > 20000:
            return {}
        raw = self.rfile.read(length) if length else b""
        try:
            return json.loads(raw.decode() or "{}")
        except Exception:
            return {}

    def do_OPTIONS(self):
        self.send_response(204)
        origin = self.origin()
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Vary", "Origin")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)
        if path == "/health":
            self.send_json(200, {
                "ok": True,
                "gate": flag("GATE_ENABLED"),
                "requests": flag("REQUESTS_ENABLED"),
                "linkedin": bool(env("LINKEDIN_CLIENT_ID") and env("LINKEDIN_CLIENT_SECRET")),
                "model": bool(env("OPENAI_API_KEY") or env("ANTHROPIC_API_KEY")),
                "mail": bool(env("RESEND_API_KEY")),
                "github": bool(env("GITHUB_TOKEN")),
            })
            return
        if path == "/auth/me":
            if not flag("GATE_ENABLED"):
                self.send_json(200, {"signedIn": False, "enabled": False})
                return
            session = unsign(read_cookie(self.headers.get("Cookie"), "kai_session"), 30 * 86400)
            if not session:
                self.send_json(200, {"signedIn": False})
                return
            self.send_json(200, {"signedIn": True, "name": session.get("name", ""), "email": session.get("email", "")})
            return
        if path == "/api/use":
            free = unsign(read_cookie(self.headers.get("Cookie"), "kai_free"), 400 * 86400)
            self.send_json(200, {"id": (free or {}).get("id", "")})
            return
        if path == "/auth/linkedin":
            self.linkedin_start(query.get("return", [""])[0])
            return
        if path == "/auth/linkedin/callback":
            self.linkedin_callback(query)
            return
        self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/use":
            self.record_use()
            return
        if parsed.path == "/auth/logout":
            self.send_json(200, {"ok": True}, [clear_cookie("kai_session")])
            return
        if parsed.path == "/api/requests":
            self.create_request()
            return
        self.send_json(404, {"error": "Not found"})

    def linkedin_start(self, back):
        if not flag("GATE_ENABLED"):
            self.send_html(404, "<p>Sign-in is switched off.</p>")
            return
        client = env("LINKEDIN_CLIENT_ID")
        redirect = env("LINKEDIN_REDIRECT_URI", "https://api.kunalai.in/auth/linkedin/callback")
        if not client or not env("LINKEDIN_CLIENT_SECRET") or not secret():
            self.send_html(503, "<p>Sign-in is not configured yet. The LinkedIn keys are missing.</p>")
            return
        state = sign({"nonce": os.urandom(8).hex(), "return": safe_return(back), "iat": int(time.time()), "exp": int(time.time()) + 600})
        params = urllib.parse.urlencode({
            "response_type": "code",
            "client_id": client,
            "redirect_uri": redirect,
            "scope": "openid profile email",
            "state": state,
        })
        self.send_response(302)
        self.send_header("Location", "https://www.linkedin.com/oauth/v2/authorization?" + params)
        self.send_header("Set-Cookie", cookie_header("kai_oauth", state, 600))
        self.end_headers()

    def linkedin_callback(self, query):
        if not flag("GATE_ENABLED"):
            self.send_html(404, "<p>Sign-in is switched off.</p>")
            return
        state = query.get("state", [""])[0]
        code = query.get("code", [""])[0]
        saved = read_cookie(self.headers.get("Cookie"), "kai_oauth")
        parsed = unsign(state, 600)
        if not code or not parsed or state != saved:
            self.send_html(400, "<p>That sign-in link expired. Go back and try again.</p>")
            return
        try:
            profile = linkedin_profile(code)
        except Exception as exc:
            print("linkedin error", type(exc).__name__)
            self.send_html(502, "<p>LinkedIn did not complete sign-in. Try again in a moment.</p>")
            return
        session = sign({
            "sub": profile.get("sub", ""),
            "name": profile.get("name", ""),
            "email": profile.get("email", ""),
            "iat": int(time.time()),
            "exp": int(time.time()) + 30 * 86400,
        })
        self.send_response(302)
        self.send_header("Location", safe_return(parsed.get("return")))
        self.send_header("Set-Cookie", cookie_header("kai_session", session, 30 * 86400))
        self.send_header("Set-Cookie", clear_cookie("kai_oauth"))
        self.end_headers()

    def record_use(self):
        body = self.read_json()
        wanted = re.sub(r"[^A-Za-z0-9-]", "", str(body.get("id", "")))[:80]
        existing = unsign(read_cookie(self.headers.get("Cookie"), "kai_free"), 400 * 86400)
        current = (existing or {}).get("id") or wanted
        cookies = []
        if current and secret() and not existing:
            cookies.append(cookie_header("kai_free", sign({"id": current, "iat": int(time.time()), "exp": int(time.time()) + 400 * 86400}), 400 * 86400))
        self.send_json(200, {"id": current}, cookies)

    def create_request(self):
        if not flag("REQUESTS_ENABLED"):
            self.send_json(404, {"error": "Prompt requests are switched off."})
            return
        body = self.read_json()
        if (body.get("company") or "").strip():
            self.send_json(200, {"ok": True, "message": "Got it. We'll email the prompt within 24 hours."})
            return
        if not body.get("consent"):
            self.send_json(400, {"error": "Tick the box so we can email you the prompt."})
            return
        email = str(body.get("email", "")).strip()
        occasion = safety.clean_user_text(body.get("occasion", ""), 200)
        details = safety.clean_user_text(body.get("details", ""), 2000)
        if not valid_email(email) or not occasion:
            self.send_json(400, {"error": "Add a real email and what the prompt is for."})
            return
        reason = safety.harmful_request(occasion + " " + details)
        if reason:
            self.send_json(400, {"error": reason})
            return
        if not (env("OPENAI_API_KEY") or env("ANTHROPIC_API_KEY")) or not env("RESEND_API_KEY") or not env("GITHUB_TOKEN") or not secret():
            self.send_json(503, {"error": "Prompt requests are not configured yet."})
            return
        ip = self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()
        if limited(ip, email.lower()):
            self.send_json(429, {"error": "That is enough requests for now. Try again tomorrow."})
            return
        try:
            generated = generate_checked(occasion, details)
        except ValueError as exc:
            self.send_json(400, {"error": str(exc)})
            return
        except Exception as exc:
            print("generate failed", type(exc).__name__)
            self.send_json(502, {"error": "The prompt could not be written just now. Try again shortly."})
            return
        item = {
            "id": "req-" + time.strftime("%Y%m%d") + "-" + os.urandom(3).hex(),
            "slug": render_prompt.slugify(generated["title"], occasion) + "-" + os.urandom(2).hex(),
            "title": generated["title"][:120],
            "promise": generated.get("promise", "")[:200],
            "prompt": generated["prompt"],
            "occasion": occasion,
            "created": time.strftime("%Y-%m-%d"),
        }
        try:
            existing = github_json("data/requested-prompts.json")
            if not isinstance(existing, list):
                existing = []
            existing.append(item)
            page = render_prompt.render_page(item)
            github_commit({
                "data/requested-prompts.json": json.dumps(existing, ensure_ascii=False, indent=2) + "\n",
                render_prompt.page_name(item): page,
            })
        except Exception as exc:
            print("publish failed", type(exc).__name__)
            self.send_json(502, {"error": "The prompt was written but could not be published. Nothing was emailed."})
            return
        link = "https://kunalai.in/" + render_prompt.page_name(item)
        mail = (
            "Here is the prompt you asked for.\n\n"
            + item["title"] + "\n\n"
            + item["prompt"] + "\n\n"
            + "Page: " + link + "\n\n"
            + "The page is committed to kunalai.in and shows up on the next publish, within 24 hours.\n"
        )
        try:
            send_mail(email, "Your kunalai.in prompt: " + item["title"], mail)
        except Exception as exc:
            print("mail failed", type(exc).__name__)
            self.send_json(502, {"error": "The prompt is published, but the email did not send. The page will still appear."})
            return
        log_request({"id": item["id"], "email": email, "occasion": occasion, "at": int(time.time())})
        self.send_json(200, {"ok": True, "message": "Got it. We'll email the prompt within 24 hours.", "url": link})


def generate_checked(occasion, details):
    last = ""
    for _ in range(2):
        raw = llm(occasion, details + (("\n\nRewrite. Do not use these: " + last) if last else ""))
        title = str(raw.get("title", "")).strip()
        promise = str(raw.get("promise", "")).strip()
        prompt = str(raw.get("prompt", "")).strip()
        blob = title + "\n" + promise + "\n" + prompt
        problems = safety.banned_terms(blob)
        if problems:
            last = ", ".join(problems)
            continue
        if not title or not prompt or "Role:" not in prompt or "Safeguard:" not in prompt:
            last = "missing structure"
            continue
        return {"title": title, "promise": promise, "prompt": prompt}
    raise ValueError("The draft did not pass the house style check. Try describing the occasion another way.")


def linkedin_profile(code):
    redirect = env("LINKEDIN_REDIRECT_URI", "https://api.kunalai.in/auth/linkedin/callback")
    form = urllib.parse.urlencode({
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect,
        "client_id": env("LINKEDIN_CLIENT_ID"),
        "client_secret": env("LINKEDIN_CLIENT_SECRET"),
    }).encode()
    req = urllib.request.Request(
        "https://www.linkedin.com/oauth/v2/accessToken",
        data=form,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=20) as res:
        token = json.loads(res.read().decode())["access_token"]
    info = urllib.request.Request(
        "https://api.linkedin.com/v2/userinfo",
        headers={"Authorization": "Bearer " + token},
    )
    with urllib.request.urlopen(info, timeout=20) as res:
        return json.loads(res.read().decode())


def main():
    port = int(env("PORT", "8787") or "8787")
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("kunalai api on 127.0.0.1:%s" % port)
    httpd.serve_forever()


if __name__ == "__main__":
    main()
