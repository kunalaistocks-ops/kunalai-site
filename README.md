# kunalai.in

The personal site of Kunal Mukherjee, Human + AI Strategist for marketing and brand teams. Hosted on GitHub Pages and rebuilt every morning at 6 AM IST by a GitHub Action.

## Pages
| Address | File | What it is |
|---|---|---|
| / | `index.html` | Homepage: the prompt library. Cards change on each visit. Not rewritten by the daily robot. |
| /explore.html | `explore.html` | All prompts. Different page from the field guide at /explore/. |
| /prompt-packs/ | `prompt-packs/index.html` | Prompt Packs, prompts grouped by role. collection-0.html to collection-10.html are the groups. /collections.html redirects here. |
| /prompt-*.html | `prompt-*.html` | One page per prompt. |
| /favourites.html | `favourites.html` | Prompts saved in this browser. |
| /about.html | `about.html` | Short about page in the prompt library. The full bio stays at /about/. |
| /about/ | `about/index.html` | Bio, career, disambiguation, Person schema |
| /human-line/ | `human-line/index.html` | The Human Line by Kunal Mukherjee (DefinedTermSet schema) |
| /the-human-line/ | `the-human-line/index.html` | Redirects to /human-line/ |
| /check/ | `check/index.html` | The Human Line Check, with an optional email of the result |
| /newsletter/ | built by the robot | What the AI!? archive, from `newsletter/links.txt` |
| /learn/ | `learn/index.html` | Learn by doing: 45 tasks, Prompt Guru and Prompt Master |
| /learn/ai-safety/ | `learn/ai-safety/index.html` | How to save yourself in an AI world: the Issue #16 safety check, two prompts and four newer tools. Hand-built from the Buffett page template; slides in `slides/` |
| /brain-gym/ | built by `scripts/build_brain_gym.py` | The 10-Minute Brain Gym, a permanent tool. Copy and prompts live in `data/brain-gym/core.json`; a new edition (leaders, students, kids) is a new JSON file with its own `path`. Run `python scripts/build_brain_gym.py` after editing. /learn/brain-gym/ redirects here. |
| /built/ | built by `scripts/build_built.py` | Things I've built: one block per tool, prompt set, newsletter and site. Edit `data/built.json`, then run `python scripts/build_built.py`. The same file feeds the Featured tools strip on the homepage (items with a `rank`) and the newsletter block. |
| /privacy.html | `privacy.html` | Privacy |
| /404.html | `404.html` | Not-found page |

## Editing
- Links and settings (Substack, Google Sheet, LinkedIn tag): `SITE` at the top of `content.js`
- Field guide chapters (camps, roles, study paths, people, reads): `content.js`
- New newsletter issue: add one line to `newsletter/links.txt` (link | title | date | topic | summary)
- Daily robot settings: `site.config.json`; word, prompt and quiz library: `data/daily.json`
- Prompt library: add a prompt in `data/prompts.json`, then run `python scripts/build_prompts.py`. That rewrites the static prompt pages. The daily robot does not.

Edit a file on GitHub with the pencil icon, then Commit changes. The site updates in about two minutes.

## Do not edit by hand
The robot (`scripts/build.py`, run by `.github/workflows/daily.yml`) rewrites `/today/` and, only if `index.html` still contains `<!--BUILD:...-->` markers, those parts of the homepage. The prompt library homepage has no markers, so the daily run leaves it alone. The robot also rewrites `sitemap.xml` (including the prompt pages, not products), `feed.xml`, `llms-full.txt`, `data/lastmod.json`, `newsletter/index.html` and the version stamps (`?v=`) on the older pages. It does not snap font sizes on the prompt library pages.

## Rules for any agent working on this site
- Facts about Kunal come only from `about/index.html` and `llms.txt`. Say "20+ years".
- Always write the framework's full name: "The Human Line by Kunal Mukherjee".
- No em or en dashes. Never mention ImagiNxt, Google, Gemini, Times Network or CMO in copy about Kunal.

## Search and AI-answer files (SEO and GEO)
- `robots.txt`: allows all crawlers, with search and AI crawlers named.
- `llms.txt`: short guide for AI assistants (hand-edited). `llms-full.txt`: long guide, rebuilt daily from `data/llms-full.md` plus the newsletter list. Edit the `.md`, not the `.txt`.
- `sitemap.xml`: rebuilt daily. A page's lastmod moves only when its content changes (hashes in `data/lastmod.json`).
- Structured data: every page carries JSON-LD. Shared ids: `https://kunalai.in/#kunal` (Person) and `https://kunalai.in/#site` (WebSite). The full Person sits on `/` and `/about/`; other pages point to it by id. Today's edition schema is written by the robot into the `EDITIONLD` block.
- New page? Add canonical, description, Open Graph and Twitter tags, a JSON-LD block, and add it to `SITEMAP_PAGES` in `scripts/build.py` and to `llms.txt`.

## How updates are installed (one zip, one upload)
1. Upload a file named `update-<anything>.zip` to the main folder (Add file, Upload files, Commit).
2. The robot in `.github/workflows/daily.yml` unpacks it into the right folders, removes every path listed in the zip's `DELETE.txt`, deletes the zip, rebuilds the site and publishes it. It takes about 2 minutes.
3. A zip can't write outside the site, can't change `.git` or `CNAME`, and never writes files under `.github`; changes to the robot itself are uploaded by hand.

## Site shell (editorial refresh)

Shared design tokens, the unified header and footer, and the card and layout refinements live in `kai-refresh.css`.
`scripts/kr_shell.py` stamps the shared head (fonts, stylesheet), header and footer onto every page and is idempotent. `build.py` and `build_kai.py` call it, so generated pages keep the same shell.

## Analytics and feedback

- `kai-analytics.js` loads on every page (added by `scripts/kr_shell.py`). It is on with GoatCounter site code `kunalai` (https://kunalai.goatcounter.com). Set `GC` to an empty string in `kai-analytics.js` to switch it off. It forwards the events the pages already raise with `track()`, counts clicks on `[data-kr-ev]` elements and any "Copy prompt" button on pages without their own `track()`. No cookies; Do Not Track is honoured.
- The "Was this useful?" block (`kai-feedback.js`) is stamped by `kr_shell.py` on the pages listed in its `FEEDBACK` map. Notes are emailed through FormSubmit; the first note triggers a one-time activation email to the site mailbox. The plan and the weekly read are in the agent notes (`site-tracking-plan.md`).
- The homepage strip and newsletter block sit between `<!--KR-TOOLS-->` and `<!--KR-NEWS-->` markers in `index.html`; do not edit between them by hand, edit `data/built.json`.
- The push filter in `.github/workflows/daily.yml` does not cover `built/**`, `brain-gym/**`, `kai-*.js` or `kai-refresh.css`. Run the "Daily update" workflow by hand (workflow_dispatch) after merging changes that only touch those.
