# Newsroom

The morning bot writes the stories. GitHub Actions captures candidates and publishes only what passes the gate.

- `candidates/YYYY-MM-DD.json` is written at 7:00 AM IST from the watch-desk feeds. No secret is required.
- `inbox/YYYY-MM-DD/<slug>.json` is where the bot commits a finished story. The format is in `INBOX.md`.
- `stories/` is the published store. Each Markdown file is the canonical record.
- `held/` keeps drafts the automatic gate refused to publish, with the reason.
- `ledger/` records captured signals and the source ledger for each published story.
- `corrections/` holds one JSON file per story.
- `derivatives/` holds reel briefs, LinkedIn angles and newsletter candidates. Nothing here is posted automatically.
- `runs/` stores each pipeline log.

Grade C is never published. Financial, health, legal or security claims publish only at grade A.
