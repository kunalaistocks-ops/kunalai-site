"""Static page for a prompt someone asked for. Shared by the API and the daily build."""
import html
import json
import re
from pathlib import Path


def slugify(title, fallback):
    text = (title or fallback or "prompt").lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return (text or "prompt")[:60]


def page_name(item):
    return "prompt-req-" + item["slug"] + ".html"


def render_page(item):
    title = html.escape(item["title"])
    prompt = html.escape(item["prompt"])
    desc = html.escape(item.get("promise") or item["title"], quote=True)
    slug = item["slug"]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | kunalai.in</title><link rel="canonical" href="https://kunalai.in/prompt-req-{slug}.html"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="description" content="{desc}"><link href="https://fonts.bunny.net/css?family=plus-jakarta-sans:400,500,600,700,800" rel="stylesheet"><link rel="stylesheet" href="/kai/kai.css"></head><body><header><div class="wrap bar"><a class="brand" href="index.html">kunalai<b>.</b>in</a><form class="search" action="explore.html"><input name="q" aria-label="Find prompts" placeholder="Find prompts for anything…"><button aria-label="Search">→</button></form><nav class="nav"><a href="explore.html">Explore</a><a href="collections.html">Collections</a><a href="about.html">About</a></nav></div></header><main class="wrap page"><p class="mk">A PROMPT YOU ASKED FOR</p><h1>{title}</h1><p class="lead">{html.escape(item.get("promise") or "")}</p><div class="prompt" id="pbox">{prompt}</div><div class="cta"><button class="btn" id="copy" type="button">Copy prompt</button><a href="#" data-ai="gpt">Open in ChatGPT</a><a href="#" data-ai="claude">Open in Claude</a></div></main><footer><div class="wrap"><span>© 2026 kunalai.in</span><nav><a href="explore.html">All prompts</a><a href="privacy.html">Privacy</a></nav></div></footer><script src="/config.js"></script><script src="/gate.js"></script><script>
document.getElementById("copy").addEventListener("click", function () {{
  var value = document.getElementById("pbox").innerText;
  var done = function () {{ var b = document.getElementById("copy"); b.textContent = "Copied"; setTimeout(function () {{ b.textContent = "Copy prompt"; }}, 1400); }};
  if (navigator.clipboard) navigator.clipboard.writeText(value).then(done).catch(function () {{}});
  else done();
}});
document.querySelector("[data-ai=gpt]").addEventListener("click", function (e) {{ e.preventDefault(); window.open("https://chatgpt.com/?q=" + encodeURIComponent(document.getElementById("pbox").innerText), "_blank", "noopener"); }});
document.querySelector("[data-ai=claude]").addEventListener("click", function (e) {{ e.preventDefault(); window.open("https://claude.ai/new?q=" + encodeURIComponent(document.getElementById("pbox").innerText), "_blank", "noopener"); }});
</script></body></html>"""


def write_all(root):
    root = Path(root)
    path = root / "data" / "requested-prompts.json"
    if not path.exists():
        return []
    items = json.loads(path.read_text(encoding="utf-8") or "[]")
    written = []
    for item in items:
        if not item.get("slug") or not item.get("prompt") or not item.get("title"):
            continue
        name = page_name(item)
        (root / name).write_text(render_page(item), encoding="utf-8")
        written.append(item)
    _update_llms(root, written)
    return written


def _update_llms(root, items):
    path = root / "llms.txt"
    if not path.exists() or "<!-- REQUESTED-PROMPTS -->" not in path.read_text(encoding="utf-8"):
        return
    lines = []
    for item in items:
        lines.append("- [" + item["title"].replace("]", "") + "](https://kunalai.in/" + page_name(item) + "): requested prompt")
    block = "<!-- REQUESTED-PROMPTS -->\n" + ("\n".join(lines) + "\n" if lines else "") + "<!-- /REQUESTED-PROMPTS -->"
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<!-- REQUESTED-PROMPTS -->.*?<!-- /REQUESTED-PROMPTS -->", block, text, count=1, flags=re.S)
    path.write_text(text, encoding="utf-8")
