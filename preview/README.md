# Preview of the AI-news-first kunalai.in (v1.0, 25 December 2026)

This folder is a preview. Nothing here is on the live site, and every page is marked noindex.

- `index.html` shows the three homepages side by side.
- `site/a`, `site/b` and `site/c` are the same seven pages in three looks: One story, Marked up (recommended) and Your window.
- `site/edition.json` holds the day's stories: what happened, why it matters, how it affects you, what to do, and sources. This is the only file that changes daily.
- `site/build.py` turns that file into the pages. Run `python3 preview/site/build.py preview/site` from the top of the repo.
- `site/site.css` holds the three looks as one set of colours and fonts each. Dropping a look means deleting its block.
- `qa.html` is a test sheet that shows several pages side by side at one width.

The notes in Kunal's voice are drafts for Kunal to edit.
