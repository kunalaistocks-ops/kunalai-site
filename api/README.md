# kunalai.in API

A small Python service for two features that stay **off** until the keys exist:

- Sign in with LinkedIn, after one free prompt
- "Tell us the occasion" requests, which write a prompt, commit it, and email it

The static site reads `config.js`. Leave `gateEnabled` and `requestsEnabled` false until this service answers on `https://api.kunalai.in`.

## Where it runs

Kunal's AWS Lightsail Ubuntu server in Mumbai, public IP `65.2.212.237`. Caddy terminates HTTPS for `api.kunalai.in` and proxies to `127.0.0.1:8787`. Nothing in this service listens on the public internet directly.

## Deploy

1. Point DNS: an A record for `api.kunalai.in` to `65.2.212.237`.
2. On the server, install Caddy and clone the repo:

```bash
sudo mkdir -p /opt/kunalai-site /var/lib/kunalai-api
sudo chown -R "$USER" /opt/kunalai-site /var/lib/kunalai-api
git clone https://github.com/kunalaistocks-ops/kunalai-site.git /opt/kunalai-site
sudo useradd --system --home /opt/kunalai-site --shell /usr/sbin/nologin kunalai || true
sudo chown -R kunalai:kunalai /var/lib/kunalai-api
```

3. Create the env file from the example and fill the keys listed below. Do not commit it.

```bash
cp /opt/kunalai-site/api/.env.example /opt/kunalai-site/api/.env
chmod 600 /opt/kunalai-site/api/.env
```

4. Install the unit and Caddy:

```bash
sudo cp /opt/kunalai-site/api/deploy/kunalai-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now kunalai-api
sudo cp /opt/kunalai-site/api/deploy/Caddyfile /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

5. Check `curl -s https://api.kunalai.in/health`. `gate` and `requests` should be false, and `linkedin`, `model`, `mail`, `github` turn true once those keys are set.
6. Turn the features on together: set `GATE_ENABLED=true` and `REQUESTS_ENABLED=true` in `.env`, restart the unit, then set the same two flags in `/config.js` on the site and commit that file. Until `config.js` is updated, the public pages do not show the gate or the form.

Python 3.10 or newer is enough. There is no pip install.

## Keys

| Name | What it is |
|---|---|
| `SESSION_SECRET` | Long random string that signs the cookies |
| `LINKEDIN_CLIENT_ID` | From the LinkedIn app |
| `LINKEDIN_CLIENT_SECRET` | From the LinkedIn app |
| `LINKEDIN_REDIRECT_URI` | `https://api.kunalai.in/auth/linkedin/callback` |
| `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` | One is enough. OpenAI is used when both are set |
| `SMTP_USER` | `kunalai.in@gmail.com` |
| `SMTP_PASSWORD` | Gmail app password, not the normal password |
| `SMTP_FROM` | `kunalai.in@gmail.com` |
| `GITHUB_TOKEN` | Fine-grained token, Contents read and write, this repo only |
| `GITHUB_REPO` | `kunalaistocks-ops/kunalai-site` |
| `GITHUB_BRANCH` | `main` |

LinkedIn app steps are in `PHASE2-NOTES.md` at the repo root.

## What the routes do

- `GET /health` shows which keys are present, not their values.
- `GET /auth/linkedin` and `/auth/linkedin/callback` run OpenID Connect with scopes `openid profile email`. The session is an httpOnly cookie. If the LinkedIn keys or `SESSION_SECRET` are missing, the route returns a short HTML message and does not redirect.
- `GET /auth/me` tells the site if that cookie is valid.
- `POST /api/use` stores the first prompt id in an httpOnly cookie so a cleared browser still counts as having used the free prompt.
- `POST /api/requests` checks a honeypot, consent, a harm filter and a rate limit, writes a prompt, commits `data/requested-prompts.json` plus the HTML page, and emails the requester. The requester's email is stored only in `/var/lib/kunalai-api/requests.jsonl`, not in the git repo. If the model, mail or GitHub key is missing, the route returns 503 and does not invent a prompt.

The daily build (`scripts/build.py`) rewrites those pages from `data/requested-prompts.json` and adds them to the sitemap, so a commit is enough for the page to publish.

## Local check

```bash
python3 api/test_phase2.py
```
