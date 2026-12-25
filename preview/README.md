# kunalai.in preview, professional edition

Version 2.0, 25 December 2026. Private preview branch. Nothing here is live; every page is marked noindex.

- `index.html` is the new homepage. Every other page is one click away.
- `earlier.html` and `site/` hold the three earlier designs, kept for reference.
- `source/` holds the builder. `python3 preview/source/build.py preview .` rebuilds every page.
- A new day needs a new `source/edition.json`. Newsletter issues, the term and the prompt are read from the live site's own files.
- Every figure in a panel comes from a source linked on the same page.
- `qa.html?p=../index,../today&w=375` shows pages side by side at phone width.
