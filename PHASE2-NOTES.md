# Phase 2: LinkedIn sign-in and prompt requests

Both features ship switched off. The public site does not show the gate or the request form until `config.js` sets `gateEnabled` and `requestsEnabled` to true, and the API `.env` sets `GATE_ENABLED` and `REQUESTS_ENABLED` to true. With the flags off, pages render as they do today. The prompt text stays in the HTML either way, so a browser without JavaScript and a search crawler still see the full prompt. The gate is an overlay on the second copy or open, not a second hidden page.

Deploy steps for the Mumbai server (static IP 65.2.212.237) are in `api/README.md`.

## Keys to create

Fill these in `api/.env` on the server. None of them belong in git.

1. `SESSION_SECRET`: a long random string (`openssl rand -hex 32`).
2. `LINKEDIN_CLIENT_ID` and `LINKEDIN_CLIENT_SECRET`: from the app below.
3. `LINKEDIN_REDIRECT_URI`: `https://api.kunalai.in/auth/linkedin/callback`
4. `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`: one model key. If both are set, OpenAI is used.
5. `SMTP_USER`: `kunalai.in@gmail.com`
6. `SMTP_PASSWORD`: a Gmail app password (Google Account, Security, 2-Step Verification, App passwords). Not the normal Gmail password.
7. `SMTP_FROM`: `kunalai.in@gmail.com`
8. `GITHUB_TOKEN`: a fine-grained personal access token on GitHub, this repository only, Contents read and write. It commits new prompts to `main`.
9. `GITHUB_REPO`: `kunalaistocks-ops/kunalai-site`
10. `GITHUB_BRANCH`: `main`

Also set `GATE_ENABLED=true` and `REQUESTS_ENABLED=true` in that same file when you are ready, then restart `kunalai-api`.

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

The site keeps working. A missing LinkedIn key makes the sign-in link show "not configured yet" instead of sending people to LinkedIn. A missing model, Gmail or GitHub key makes the request form say the service is not configured, and it does not call a model or send mail.
