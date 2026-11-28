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
| `RESEND_API_KEY` | From Resend, after kunalai.in is verified. If this is empty the request route says it is not configured and does not send |
| `MAIL_FROM` | Defaults to `kunalai.in <prompts@kunalai.in>` |
| `MAIL_REPLY_TO` | `kunalai.in@gmail.com` |
| `GITHUB_TOKEN` | Fine-grained token, Contents read and write, this repo only |
| `GITHUB_REPO` | `kunalaistocks-ops/kunalai-site` |
| `GITHUB_BRANCH` | `main` |

LinkedIn app steps are in `PHASE2-NOTES.md` at the repo root.

## What the routes do

- `GET /health` shows which keys are present, not their values.
- `GET /auth/linkedin` and `/auth/linkedin/callback` run OpenID Connect with scopes `openid profile email`. The session is an httpOnly cookie. If the LinkedIn keys or `SESSION_SECRET` are missing, the route returns a short HTML message and does not redirect.
- `GET /auth/me` tells the site if that cookie is valid.
- `POST /api/use` stores the first prompt id in an httpOnly cookie so a cleared browser still counts as having used the free prompt.
- `POST /api/requests` checks a honeypot, consent, a harm filter and a rate limit, writes a prompt, commits `data/requested-prompts.json` plus the HTML page, and emails the requester through the Resend HTTP API (`https://api.resend.com/emails`). The requester's email is stored only in `/var/lib/kunalai-api/requests.jsonl`, not in the git repo. If the model, `RESEND_API_KEY` or GitHub key is missing, the route returns 503 and does not send.

## Verify kunalai.in in Resend

Mail is sent from `prompts@kunalai.in`, so verify the root domain `kunalai.in`, not only a subdomain. Replies go to `kunalai.in@gmail.com`.

1. In Resend, open Domains and add `kunalai.in`. Pick the region closest to readers. Tokyo (`ap-northeast-1`) is the closest region Resend offers to Mumbai.
2. Open that domain's Records tab and add every record it shows, at the DNS host that actually serves kunalai.in. Paste the values. Do not retype the DKIM key. Leave the root MX for existing mail alone. Resend's records sit on `send` and `resend._domainkey`, not on the apex MX.
3. The Records tab shows one of these two sets. Use the set on screen.

   TXT and MX (older domains):

   | Type | Host | Value |
   |---|---|---|
   | TXT | `resend._domainkey` | the DKIM `p=...` string from the Records tab |
   | TXT | `send` | the SPF value from the Records tab, usually `v=spf1 include:amazonses.com ~all` |
   | MX | `send` | priority 10, `feedback-smtp.ap-northeast-1.amazonses.com` if you chose Tokyo. The region in this host must match the region in the dashboard. If the DNS panel appends your domain, end the value with a dot. |

   CNAME (domains added after August 2026, which is the set a new domain shows now):

   | Type | Host | Value |
   |---|---|---|
   | TXT | `resend._domainkey` | the DKIM value from the Records tab |
   | CNAME | `send` | the host from the Records tab. DNS only. Do not proxy it. |
   | CNAME | `rsend` | the host from the Records tab. DNS only. Do not proxy it. |

4. Add DMARC if you do not already have it: TXT on `_dmarc` with `v=DMARC1; p=none; rua=mailto:kunalai.in@gmail.com`.
5. Wait until the domain shows verified (often within 15 minutes, sometimes up to 72 hours), then put the API key in `RESEND_API_KEY`. `curl -s https://api.kunalai.in/health` should then show `"mail": true`.

The daily build (`scripts/build.py`) rewrites those pages from `data/requested-prompts.json` and adds them to the sitemap, so a commit is enough for the page to publish.

## Local check

```bash
python3 api/test_phase2.py
```
