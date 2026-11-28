# Phase 2: LinkedIn sign-in and prompt requests

Both features ship switched off. The public site does not show the gate or the request form until `config.js` sets `gateEnabled` and `requestsEnabled` to true, and the API `.env` sets `GATE_ENABLED` and `REQUESTS_ENABLED` to true. With the flags off, pages render as they do today. The prompt text stays in the HTML either way, so a browser without JavaScript and a search crawler still see the full prompt. The gate is an overlay on the second copy or open, not a second hidden page.

Deploy steps for the Mumbai server (static IP 65.2.212.237) are in `api/README.md`.

## Keys to create

Fill these in `api/.env` on the server. None of them belong in git.

1. `SESSION_SECRET`: a long random string (`openssl rand -hex 32`).
2. `LINKEDIN_CLIENT_ID` and `LINKEDIN_CLIENT_SECRET`: from the app below.
3. `LINKEDIN_REDIRECT_URI`: `https://api.kunalai.in/auth/linkedin/callback`
4. `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`: one model key. If both are set, OpenAI is used.
5. `RESEND_API_KEY`: from Resend, after kunalai.in is verified (steps below). If this is empty, the request route says it is not configured and does not send.
6. `MAIL_FROM`: defaults to `kunalai.in <prompts@kunalai.in>`.
7. `MAIL_REPLY_TO`: `kunalai.in@gmail.com`.
8. `GITHUB_TOKEN`: a fine-grained personal access token on GitHub, this repository only, Contents read and write. It commits new prompts to `main`.
9. `GITHUB_REPO`: `kunalaistocks-ops/kunalai-site`
10. `GITHUB_BRANCH`: `main`

Also set `GATE_ENABLED=true` and `REQUESTS_ENABLED=true` in that same file when you are ready, then restart `kunalai-api`.

## Verify kunalai.in in Resend

Mail goes out through `https://api.resend.com/emails` as `kunalai.in <prompts@kunalai.in>`, with replies to `kunalai.in@gmail.com`. Verify the root domain `kunalai.in`. Verifying only a subdomain would not allow that from-address.

1. Sign in at https://resend.com/domains and add the domain `kunalai.in`.
2. Choose a region. Tokyo (`ap-northeast-1`) is the closest region Resend offers to Mumbai.
3. Leave the Return-Path as the default `send.kunalai.in` unless you already use that name.
4. Open the Records tab. Add every row it shows at the DNS host that serves kunalai.in (the nameservers a lookup of kunalai.in returns). Paste the values. The DKIM string is unique to this domain, so copy it from the tab rather than from this note. Do not change the apex MX that already receives mail. These records are on `send` and `resend._domainkey`.
5. Match the shape on the Records tab.

   If it shows TXT and MX:

   - TXT `resend._domainkey` → the DKIM `p=...` value from the tab.
   - TXT `send` → the SPF value from the tab (usually `v=spf1 include:amazonses.com ~all`).
   - MX `send`, priority 10 → `feedback-smtp.ap-northeast-1.amazonses.com` when the region is Tokyo. The region in that host must be the region you picked. If your DNS panel appends `kunalai.in` onto the value, add a trailing dot: `feedback-smtp.ap-northeast-1.amazonses.com.`

   If it shows CNAME records (domains added after August 2026):

   - TXT `resend._domainkey` → the DKIM value from the tab.
   - CNAME `send` → the host from the tab. DNS only. If the panel has a proxy switch, leave it off.
   - CNAME `rsend` → the host from the tab. DNS only, not proxied.

6. Add DMARC if `_dmarc.kunalai.in` does not already exist: a TXT record named `_dmarc` with value `v=DMARC1; p=none; rua=mailto:kunalai.in@gmail.com`.
7. Wait until the domain status is verified. That is often about 15 minutes and can take up to 72 hours. Then create an API key and set `RESEND_API_KEY`. Until that key is set, prompt requests answer that email is not configured and nothing is sent.

Check the records from a terminal once they should have propagated:

```bash
nslookup -type=TXT resend._domainkey.kunalai.in
nslookup -type=TXT send.kunalai.in
nslookup -type=MX send.kunalai.in
nslookup -type=CNAME send.kunalai.in
nslookup -type=CNAME rsend.kunalai.in
```

You want the same values the Records tab shows. Use the TXT and MX lookups for the older set, and the CNAME lookups when the tab shows CNAMEs.

## Create the LinkedIn app

1. Open https://www.linkedin.com/developers/apps and sign in with the LinkedIn account that should own the app.
2. Click Create app.
3. App name: `kunalai.in`. LinkedIn Page: a page you admin (the company page for kunalai, or your own). Privacy policy URL: `https://kunalai.in/privacy.html`. App logo: any square image. Tick the legal agreement and create the app.
4. Open the Products tab. Find **Sign In with LinkedIn using OpenID Connect** and click Request access. It is the OpenID product, not "Share on LinkedIn" and not "Marketing Developer Platform". Access is usually approved immediately.
5. Open the Auth tab. Under OAuth 2.0 settings, add this redirect URL exactly:

   `https://api.kunalai.in/auth/linkedin/callback`

   Authorized redirect URLs must match `LINKEDIN_REDIRECT_URI` character for character, including `https`.
6. Confirm the OAuth 2.0 scopes listed on the Auth tab include `openid`, `profile` and `email`. Those three come with the OpenID product. Do not add extra scopes.
7. On the Auth tab, copy the Client ID into `LINKEDIN_CLIENT_ID` and the Client Secret into `LINKEDIN_CLIENT_SECRET`.
8. Leave the app in development until you have signed in once yourself. LinkedIn development apps can be used by the people you add under the app's team. Add your own LinkedIn account there before the first test. When you want any visitor to sign in, move the app as LinkedIn instructs for production use of that product.

## Switch the site on

1. `curl -s https://api.kunalai.in/health` should show `linkedin`, `model`, `mail` and `github` as true.
2. In `config.js` set `gateEnabled: true` and `requestsEnabled: true`. Commit and push. GitHub Pages then starts showing the gate and the form.
3. Sign in once from a prompt page. The second prompt should offer LinkedIn, and after sign-in the cookie should let you copy without the gate.
4. Send yourself one occasion request. You should get the email, and `data/requested-prompts.json` on `main` should gain one object with no email address in it.

## If something is missing

The site keeps working. A missing LinkedIn key makes the sign-in link show "not configured yet" instead of sending people to LinkedIn. A missing model, Resend or GitHub key makes the request form say the service is not configured, and it does not call a model or send mail.
