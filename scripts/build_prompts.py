#!/usr/bin/env python3
"""Build the static prompt library from data/prompts.json.

The 20 original prompts stay in the page shell, word for word.
New prompts are appended from the data file. Run this after editing
data/prompts.json. The daily build (scripts/build.py) does not rewrite
these pages.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "prompts.json"

# Covers already on the collections page. New collections get their own.
BASE_COLLECTIONS = [
    {"file": "collection-0.html", "title": "Thoughtful gifts", "alt": "Thoughtful gifts",
     "img": "1513885535751-8b9238bd345a", "ids": ["gift", "priceless"]},
    {"file": "collection-1.html", "title": "Family & memories", "alt": "Family & memories",
     "img": "1581579438747-1dc8d17bbce4", "ids": ["memories", "museum", "birthday"]},
    {"file": "collection-2.html", "title": "Food & family meals", "alt": "Food & family meals",
     "img": "1585937421612-70a008356fbe", "ids": ["food", "tiffin"]},
    {"file": "collection-3.html", "title": "Weekends & travel", "alt": "Weekends & travel",
     "img": "1475503572774-15a45e5d60b9", "ids": ["weekend", "getaway", "dog"]},
    {"file": "collection-4.html", "title": "Money & smart buying", "alt": "Money & smart buying",
     "img": "1579621970563-ebec7560ff3e", "ids": ["money", "phones", "rentbuy"]},
    {"file": "collection-5.html", "title": "Work & careers", "alt": "Work & careers",
     "img": "1499750310107-5fef28a66643", "ids": ["inbox", "salary"]},
    {"file": "collection-6.html", "title": "Business & freelancing", "alt": "Business & freelancing",
     "img": "1441986300917-64674bd600d8", "ids": ["customers", "freelance"]},
    {"file": "collection-7.html", "title": "Celebrations", "alt": "Celebrations",
     "img": "1528605248644-14dd04022da1", "ids": ["party", "speech", "birthday"]},
]
NEW_COLLECTIONS = [
    {"file": "collection-8.html", "title": "Home", "alt": "Home",
     "img": "1505691938895-1758d7feb511", "ids": []},
    {"file": "collection-9.html", "title": "School & growing up", "alt": "School & growing up",
     "img": "1503676260728-1c00da094a0b", "ids": []},
    {"file": "collection-10.html", "title": "Creativity & learning", "alt": "Creativity & learning",
     "img": "1457369804613-52c61a468e7d", "ids": ["learn"]},
]

BANNED = ("\u2014", "\u2013", "Gemini", "Google", "Imagi" + "Nxt", "Imagi" + "NXT", "Times Network")


def js(value):
    return json.dumps(value, ensure_ascii=False)


def tmpl(text, lowers):
    """Turn {field} into a JS template expression. Other braces are not allowed."""
    def repl(match):
        key = match.group(1)
        if key in lowers:
            return "${v." + key + ".toLowerCase()}"
        return "${v." + key + "}"
    if re.search(r"\{[^a-zA-Z0-9_]", text or ""):
        raise SystemExit("bad brace in: " + text[:80])
    body = re.sub(r"\{([a-zA-Z0-9_]+)\}", repl, text or "")
    body = body.replace("\\", "\\\\").replace("`", "\\`")
    return "`" + body + "`"


def maybe(text, lowers):
    if text and "{" in text:
        return tmpl(text, set(lowers or []))
    return js(text or "")


def emit_loc(loc):
    if not loc:
        return None
    if loc == "local":
        return "LOCAL()"
    if isinstance(loc, dict):
        return "IN()?" + js(loc["in"]) + ":" + js(loc.get("gl") or "")
    return js(loc)


def emit_ctl(item):
    bits = ["{k:" + js(item["k"]) + ",lab:" + js(item["lab"])]
    opts = item.get("opts")
    if isinstance(opts, dict):
        bits.append(",opts:()=>IN()?" + js(opts["in"]) + ":" + js(opts["gl"]))
    elif opts:
        bits.append(",opts:" + js(opts))
    if item.get("ph"):
        bits.append(",ph:" + js(item["ph"]))
    bits.append("}")
    return "".join(bits)


def emit_call(block, lowers):
    out = block.get("out") or block.get("fmt") or ""
    args = [
        js(block["role"]),
        maybe(block["ctx"], lowers),
        maybe(block["con"], lowers),
        maybe(out, lowers),
    ]
    loc = emit_loc(block.get("loc"))
    if loc:
        args.append(loc)
    return "v=>B(" + ",".join(args) + ")"


def emit_card(prompt):
    lowers = prompt.get("lower") or []
    bits = [
        "{id:" + js(prompt["id"]),
        "t:" + js(prompt["t"]),
        "s:" + js(prompt["s"]),
        "img:" + js(prompt["img"]),
        "ar:" + js(prompt.get("ar") or "4/3"),
        "r:" + js(prompt["r"]),
        "cat:" + js(prompt["cat"]),
    ]
    if prompt.get("money"):
        bits.append("money:1")
    bits.append("kw:" + js(prompt["kw"]))
    bits.append("promise:" + js(prompt["promise"]))
    if prompt.get("guard"):
        bits.append("guard:" + js(prompt["guard"]))
    bits.append("ctl:[" + ",".join(emit_ctl(c) for c in prompt["ctl"]) + "]")
    if prompt.get("steps"):
        steps = []
        for step in prompt["steps"]:
            steps.append("[" + js(step["name"]) + "," + emit_call(step, lowers) + "]")
        bits.append("steps:[" + ",".join(steps) + "]")
    else:
        bits.append("build:" + emit_call(prompt, lowers))
    # bits[0] already starts with "{id:"
    return ",".join(bits) + "}"


def check_copy(prompts):
    blob = json.dumps(prompts, ensure_ascii=False)
    for term in BANNED:
        if term in ("\u2014", "\u2013"):
            if term in blob:
                raise SystemExit("banned dash in prompt data")
        elif re.search(r"\b" + re.escape(term) + r"\b", blob, re.I):
            raise SystemExit("banned term in prompt data: " + term)
    for prompt in prompts:
        if prompt.get("steps") and len(prompt["steps"]) != 3:
            raise SystemExit(prompt["id"] + " needs exactly 3 steps")
        nctl = len(prompt["ctl"])
        if not 2 <= nctl <= 4:
            raise SystemExit(prompt["id"] + " needs 2 to 4 controls, has " + str(nctl))


def extract_cards(text):
    start = text.find("const CARDS=[")
    end = text.find("\nconst PRODUCTS=", start)
    if start < 0 or end < 0:
        raise SystemExit("CARDS block not found")
    body = text[start + len("const CARDS=["):end].rstrip()
    if body.endswith("];"):
        body = body[:-2].rstrip()
    return body


def replace_cards(text, cards_js):
    start = text.find("const CARDS=[")
    end = text.find("\nconst PRODUCTS=", start)
    if start < 0 or end < 0:
        raise SystemExit("CARDS block not found")
    note = "/* ---------- The library ---------- */\n"
    # keep a single note by replacing the old comment if it sits just above
    prefix = text[:start]
    old_note = "/* ---------- The library: 20 moments ---------- */\n"
    if prefix.endswith(old_note):
        prefix = prefix[:-len(old_note)] + note
    elif "The library:" not in prefix[-80:]:
        prefix = prefix + note
    return prefix + "const CARDS=[\n" + cards_js + "\n];" + text[end:]


def patch_filters(text):
    text = text.replace(
        'const CATS=[["all","All"],["every","Every day"],["some","Sometimes"],["big","Big moments"],["gifts","Gifts"],["family","Family"],["food","Food"],["weekends","Weekends"],["money","Money"],["work","Work"],["business","Business"],["surprise","Surprise me"]];',
        'const CATS=[["all","All"],["every","Every day"],["some","Sometimes"],["big","Big moments"],["gifts","Gifts"],["family","Family"],["food","Food"],["weekends","Weekends"],["money","Money"],["work","Work"],["business","Business"],["home","Home"],["learn","Learn"],["surprise","Surprise me"]];',
    )
    if "home:" not in text[text.find("const ICON="):text.find("const ICON=") + 2500]:
        text = text.replace(
            "surprise:'<path d=\"M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z\"/><path d=\"M19 3v4M17 5h4M5 17v4M3 19h4\"/>'",
            "home:'<path d=\"M3 10.5 12 3l9 7.5\"/><path d=\"M5 9.5V21h14V9.5\"/>',"
            "learn:'<path d=\"M4 19.5A2.5 2.5 0 0 1 6.5 17H20\"/><path d=\"M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z\"/>',"
            "surprise:'<path d=\"M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z\"/><path d=\"M19 3v4M17 5h4M5 17v4M3 19h4\"/>'",
            1,
        )
    return text


def retune_originals(cards_js):
    """Learning prompt belongs in Learn, not Work."""
    old = '{id:"learn",t:"Learn anything in 20 minutes a day",s:"Every day · Learning",img:"1522202176988-66273c2fd55f",ar:"4/5",r:"every",cat:"work"'
    new = '{id:"learn",t:"Learn anything in 20 minutes a day",s:"Every day · Learning",img:"1522202176988-66273c2fd55f",ar:"4/5",r:"every",cat:"learn"'
    if old in cards_js:
        return cards_js.replace(old, new, 1)
    if new not in cards_js:
        raise SystemExit("could not retune the learn prompt")
    return cards_js


def img_url(photo, w):
    return "/images/prompts/" + photo + ".jpg"


def fit_desc(desc):
    """Keep a meta description in the 120 to 160 character band answer engines expect."""
    desc = " ".join(desc.split())
    if len(desc) > 160:
        desc = desc[:157].rsplit(" ", 1)[0].rstrip(".,;:") + "."
    if len(desc) < 120:
        extra = " Free on kunalai.in."
        if len(desc) + len(extra) <= 160:
            desc = desc.rstrip(".") + "." + extra
    return desc


def prompt_desc(title, promise):
    base = (promise or title).strip().rstrip(".")
    desc = base + ". A free prompt by Kunal Mukherjee. Personalise it, then copy it into ChatGPT or Claude."
    return fit_desc(desc)


def related_html(ids, by_id):
    parts = []
    for pid in ids:
        card = by_id[pid]
        parts.append(
            '<a href="prompt-' + pid + '.html"><img src="' + img_url(card["img"], 720) + '" alt="'
            + html.escape(card["t"], quote=True) + '" width="720" height="480"><h2>'
            + html.escape(card["t"]) + "</h2><p>"
            + html.escape(card["promise"]) + "</p></a>"
        )
    return "".join(parts)


def related_ids(prompt, prompts, by_col):
    pool = [p["id"] for p in prompts if p["id"] != prompt["id"] and p.get("col") == prompt.get("col")]
    if len(pool) < 4:
        pool += [p["id"] for p in prompts if p["id"] != prompt["id"] and p["id"] not in pool and p["cat"] == prompt["cat"]]
    if len(pool) < 4:
        pool += [p["id"] for p in prompts if p["id"] != prompt["id"] and p["id"] not in pool]
    # keep images unique on the related row
    picked = []
    seen_img = {prompt["img"]}
    for pid in pool:
        img = next(p["img"] for p in prompts if p["id"] == pid)
        if img in seen_img:
            continue
        seen_img.add(img)
        picked.append(pid)
        if len(picked) == 4:
            break
    return picked


def customise_prompt_page(template, prompt, rel, by_id):
    title = prompt["t"]
    desc = prompt_desc(title, prompt.get("promise") or "")
    photo = prompt["img"]
    page = template
    page = re.sub(r"<title>.*?</title>", "<title>" + html.escape(title) + " | kunalai.in</title>", page, count=1)
    page = re.sub(
        r'<link rel="canonical" href="https://kunalai.in/prompt-[^"]+\.html">',
        '<link rel="canonical" href="https://kunalai.in/prompt-' + prompt["id"] + '.html">',
        page,
        count=1,
    )
    page = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + html.escape(desc, quote=True) + '">', page, count=1)
    page = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + html.escape(title, quote=True) + '">', page, count=1)
    page = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + html.escape(desc, quote=True) + '">', page, count=1)
    page = re.sub(
        r'<meta property="og:image" content="[^"]*">',
        '<meta property="og:image" content="https://kunalai.in/images/prompts/' + photo + '.jpg">',
        page,
        count=1,
    )
    if 'name="twitter:card"' not in page:
        page = page.replace(
            '<meta property="og:image" content="https://kunalai.in/images/prompts/' + photo + '.jpg">',
            '<meta property="og:image" content="https://kunalai.in/images/prompts/' + photo + '.jpg">'
            '<meta name="twitter:card" content="summary_large_image">'
            '<meta name="twitter:title" content="' + html.escape(title, quote=True) + '">'
            '<meta name="twitter:description" content="' + html.escape(desc, quote=True) + '">'
            '<meta name="twitter:image" content="https://kunalai.in/images/prompts/' + photo + '.jpg">',
            1,
        )
    page = re.sub(r'data-id="[^"]*"', 'data-id="' + prompt["id"] + '"', page, count=1)
    page = re.sub(
        r'<img id="detailImage" alt="[^"]*" src="[^"]*">',
        '<img id="detailImage" alt="' + html.escape(title, quote=True) + '" src="' + img_url(photo, 1000) + '">',
        page,
        count=1,
    )
    page = re.sub(r'<h1>[^<]*</h1>', "<h1>" + html.escape(title) + "</h1>", page, count=1)
    page = re.sub(
        r'<div class="collection-grid" id="related8">.*?</div>',
        '<div class="collection-grid" id="related8">' + related_html(rel, by_id) + "</div>",
        page,
        count=1,
        flags=re.S,
    )
    page = re.sub(
        r'related8"\)\.innerHTML=\[[^\]]*\]',
        'related8").innerHTML=[' + ",".join(js(i) for i in rel) + "]",
        page,
        count=1,
    )
    return page


def pack_desc(title, n):
    noun = "prompt" if n == 1 else "prompts"
    desc = title + ": " + str(n) + " free " + noun + " by Kunal Mukherjee. Personalise one, then copy it into ChatGPT or Claude."
    if len(desc) < 120:
        desc = desc.rstrip(".") + ". Part of Prompt Packs on kunalai.in."
    return fit_desc(desc)


def set_collection_page(text, col, count_ids):
    title = col["title"]
    desc = pack_desc(title, len(count_ids))
    text = re.sub(r"<title>.*?</title>", "<title>" + html.escape(title) + " | kunalai.in</title>", text, count=1)
    text = re.sub(
        r'<meta name="description" content="[^"]*">',
        '<meta name="description" content="' + html.escape(desc, quote=True) + '">',
        text,
        count=1,
    )
    text = re.sub(
        r'<meta property="og:title" content="[^"]*">',
        '<meta property="og:title" content="' + html.escape(title, quote=True) + '">',
        text,
        count=1,
    )
    text = re.sub(
        r'<meta property="og:description" content="[^"]*">',
        '<meta property="og:description" content="' + html.escape(desc, quote=True) + '">',
        text,
        count=1,
    )
    text = re.sub(
        r'<meta property="og:image" content="(/[^"]+)">',
        r'<meta property="og:image" content="https://kunalai.in\1">',
        text,
        count=1,
    )
    if 'name="twitter:card"' not in text:
        image = re.search(r'<meta property="og:image" content="([^"]+)">', text)
        image_url = image.group(1) if image else "https://kunalai.in/og-image.png"
        twitter = (
            '<meta name="twitter:card" content="summary_large_image">'
            '<meta name="twitter:title" content="' + html.escape(title, quote=True) + '">'
            '<meta name="twitter:description" content="' + html.escape(desc, quote=True) + '">'
            '<meta name="twitter:image" content="' + html.escape(image_url, quote=True) + '">'
        )
        if 'property="og:image"' in text:
            text = re.sub(
                r'(<meta property="og:image" content="[^"]*">)',
                r'\1' + twitter,
                text,
                count=1,
            )
        else:
            text = text.replace("</title>", "</title>" + twitter, 1)
    text = re.sub(
        r'<link rel="canonical" href="https://kunalai.in/collection-\d+\.html">',
        '<link rel="canonical" href="https://kunalai.in/' + col["file"] + '">',
        text,
        count=1,
    )
    text = re.sub(r"<h1>[^<]*</h1>", "<h1>" + html.escape(title) + "</h1>", text, count=1)
    ids_js = ",".join(js(i) for i in count_ids)
    text = re.sub(
        r'filter\(c=>\[[^\]]*\]\.includes\(c\.id\)\)',
        "filter(c=>[" + ids_js + "].includes(c.id))",
        text,
        count=1,
    )
    return text


def collection_card(col, n):
    return (
        '<a href="/' + col["file"] + '"><img src="https://images.unsplash.com/photo-' + col["img"]
        + '?auto=format&fit=crop&w=900&q=80" alt="' + html.escape(col["alt"], quote=True) + '"><h3>'
        + html.escape(col["title"]) + "</h3><p>" + str(n) + (" prompt" if n == 1 else " prompts") + "</p></a>"
    )


def landing_catalog(original_js, prompts):
    """Original 20 stay first in source order, then every new prompt."""
    rows = []
    # Titles are either "..." or ["...", "..."] (the same line in both locales).
    pat = re.compile(
        r'\{id:"([^"]+)",t:(?:"([^"]*)"|\[\"([^"]*)\",\"[^"]*\"\]),s:"([^"]*)",img:"([^"]+)"'
    )
    for match in pat.finditer(original_js):
        title = match.group(2) or match.group(3)
        rows.append({"id": match.group(1), "t": title, "s": match.group(4), "img": match.group(5)})
    seen = {row["id"] for row in rows}
    for prompt in prompts:
        if prompt["id"] in seen:
            continue
        rows.append({"id": prompt["id"], "t": prompt["t"], "s": prompt["s"], "img": prompt["img"]})
    return rows


def js_catalog(rows):
    parts = []
    for row in rows:
        parts.append(
            "{id:" + js(row["id"]) + ",t:" + js(row["t"]) + ",s:" + js(row["s"]) + ",img:" + js(row["img"]) + "}"
        )
    return "[" + ",".join(parts) + "]"


def update_llms(prompts, rows):
    lines = []
    for row in rows:
        lines.append("- [" + row["t"].replace("]", "") + "](https://kunalai.in/prompt-" + row["id"] + ".html): " + row["s"])
    block = "<!-- PROMPT-LIST -->\n" + "\n".join(lines) + "\n<!-- /PROMPT-LIST -->"
    # llms.txt stays short; the prompt list lives in data/llms-full.md only.
    full = ROOT / "data" / "llms-full.md"
    md = full.read_text(encoding="utf-8")
    section = (
        "- Each prompt has its own page. Full list:\n\n"
        + block
    )
    if "<!-- PROMPT-LIST -->" in md:
        md = re.sub(r"<!-- PROMPT-LIST -->.*?<!-- /PROMPT-LIST -->", block, md, count=1, flags=re.S)
    else:
        old = "- Each prompt has its own page, for example https://kunalai.in/prompt-gift.html and https://kunalai.in/prompt-food.html"
        if old not in md:
            raise SystemExit("llms-full prompt line missing")
        md = md.replace(old, section)
    full.write_text(md, encoding="utf-8")
    # Keep the published full file in step with the source the daily build copies.
    published = ROOT / "llms-full.txt"
    if published.exists():
        pub = published.read_text(encoding="utf-8")
        if "<!-- PROMPT-LIST -->" in pub:
            pub = re.sub(r"<!-- PROMPT-LIST -->.*?<!-- /PROMPT-LIST -->", block, pub, count=1, flags=re.S)
        elif old in pub:
            pub = pub.replace(old, section)
        else:
            # insert after the short prompt-library blurb if the example line differs
            pub = pub.replace(
                "- Each prompt has its own page, for example https://kunalai.in/prompt-gift.html and https://kunalai.in/prompt-food.html\n",
                section + "\n",
            )
        published.write_text(pub, encoding="utf-8")


def update_sitemap(extra_files):
    path = ROOT / "sitemap.xml"
    text = path.read_text(encoding="utf-8")
    added = []
    for name in extra_files:
        loc = "https://kunalai.in/" + name
        if "<loc>" + loc + "</loc>" in text:
            continue
        added.append("<url><loc>" + loc + "</loc><lastmod>2026-11-28</lastmod></url>")
    if added:
        text = text.replace("</urlset>", "".join(added) + "</urlset>")
        path.write_text(text, encoding="utf-8")
    return len(added)


def main():
    prompts = json.loads(DATA.read_text(encoding="utf-8"))
    check_copy(prompts)
    ids = [p["id"] for p in prompts]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate prompt id")
    images = [p["img"] for p in prompts]
    if len(images) != len(set(images)):
        raise SystemExit("duplicate prompt image in new data")

    explore = (ROOT / "explore.html").read_text(encoding="utf-8")
    original = retune_originals(extract_cards(explore))
    # Re-runs should keep the original 20 cards and replace anything appended.
    cut = original.find('{id:"diwali-gifts"')
    if cut > 0:
        original = original[:cut].rstrip().rstrip(",")
    # original images must not collide with new ones
    original_imgs = set(re.findall(r'img:"([^"]+)"', original))
    clash = original_imgs.intersection(images)
    if clash:
        raise SystemExit("image already used: " + ", ".join(sorted(clash)))

    new_js = ",\n".join(emit_card(p) for p in prompts)
    cards_js = original.rstrip().rstrip(",") + ",\n" + new_js

    shell_names = [
        "explore.html", "favourites.html", "about.html", "prompt-packs/index.html",
    ] + [c["file"] for c in BASE_COLLECTIONS]
    shells = {}
    for name in shell_names:
        raw = (ROOT / name).read_text(encoding="utf-8")
        # About and a few guides share the shell list but are not library pages.
        if "const CARDS=[" not in raw or "\nconst PRODUCTS=" not in raw:
            shells[name] = raw
            continue
        shells[name] = patch_filters(replace_cards(raw, cards_js))

    # Prompt metadata for related links: originals + new
    catalog_rows = landing_catalog(original, prompts)
    by_id = {row["id"]: row for row in catalog_rows}
    for prompt in prompts:
        by_id[prompt["id"]]["promise"] = prompt["promise"]
        by_id[prompt["id"]]["cat"] = prompt["cat"]
        by_id[prompt["id"]]["col"] = prompt["col"]
    # promises for originals, parsed lightly (cards span several lines)
    for cid, card in by_id.items():
        if card.get("promise"):
            continue
        block = re.search(r'id:"' + re.escape(cid) + r'"[\s\S]{0,800}?promise:"((?:\\.|[^"\\])*)"', original)
        cat = re.search(r'id:"' + re.escape(cid) + r'"[\s\S]{0,400}?cat:"([^"]+)"', original)
        if not block:
            raise SystemExit("no promise for " + cid)
        card["promise"] = bytes(block.group(1), "utf-8").decode("unicode_escape")
        if cat:
            card["cat"] = cat.group(1)

    cols = [dict(c) for c in BASE_COLLECTIONS + NEW_COLLECTIONS]
    by_file = {c["file"]: c for c in cols}
    for prompt in prompts:
        targets = [prompt["col"]] + list(prompt.get("also") or [])
        for key in targets:
            filename = "collection-" + str(key) + ".html"
            if filename not in by_file:
                raise SystemExit("unknown collection " + filename)
            if prompt["id"] not in by_file[filename]["ids"]:
                by_file[filename]["ids"].append(prompt["id"])

    # Move learn off the work collection if it is still listed there.
    work = by_file["collection-5.html"]["ids"]
    if "learn" in work:
        work.remove("learn")

    # Cover images must be unique on the collections page.
    covers = [c["img"] for c in cols]
    if len(covers) != len(set(covers)):
        raise SystemExit("duplicate collection cover")

    for col in cols:
        if col["file"] in shells:
            shells[col["file"]] = set_collection_page(shells[col["file"]], col, col["ids"])
        else:
            shells[col["file"]] = set_collection_page(shells["collection-0.html"], col, col["ids"])

    # Rebuild the collections grid in the same card markup.
    grid = "".join(collection_card(c, len(c["ids"])) for c in cols)
    collections = shells["prompt-packs/index.html"]
    # Featured group: everything before the KAI-COLLECTIONS marker. The category group after it is built by build_kai.py.
    start = collections.find('<div class="collection-grid"><a href="/collection-0.html">')
    end = collections.find('</div></section><section class="kr-taxonomy">', start)
    if end < 0:
        end = collections.find("<!-- KAI-COLLECTIONS -->", start)
    if start < 0 or end < 0:
        raise SystemExit("collections grid not found")
    shells["prompt-packs/index.html"] = collections[:start] + '<div class="collection-grid">' + grid + collections[end:]

    # Existing prompt pages: swap the library, then refresh related rows.
    prompt_template = patch_filters(replace_cards((ROOT / "prompt-gift.html").read_text(encoding="utf-8"), cards_js))
    all_meta = []
    for row in catalog_rows:
        card = by_id[row["id"]]
        card.setdefault("col", "0")
        all_meta.append(card)

    def col_of(pid):
        for col in cols:
            if pid in col["ids"]:
                return col["file"]
        return ""

    for card in all_meta:
        card["col"] = col_of(card["id"])

    for card in all_meta:
        rel = []
        seen_img = {card["img"]}
        mates = [c for c in all_meta if c["id"] != card["id"] and c.get("col") == card.get("col")]
        mates += [c for c in all_meta if c["id"] != card["id"] and c not in mates and c.get("cat") == card.get("cat")]
        mates += [c for c in all_meta if c["id"] != card["id"] and c not in mates]
        for mate in mates:
            if mate["img"] in seen_img:
                continue
            seen_img.add(mate["img"])
            rel.append(mate["id"])
            if len(rel) == 4:
                break
        page = customise_prompt_page(prompt_template, card, rel, by_id)
        (ROOT / ("prompt-" + card["id"] + ".html")).write_text(page, encoding="utf-8")

    for name, text in shells.items():
        (ROOT / name).write_text(text, encoding="utf-8")

    # Landing shuffle pool.
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    catalog = js_catalog(catalog_rows)
    index2, n = re.subn(r"var ALL=\[[\s\S]*?\];", "var ALL=" + catalog + ";", index, count=1)
    if n != 1:
        raise SystemExit("landing catalog not replaced")
    (ROOT / "index.html").write_text(index2, encoding="utf-8")

    update_llms(prompts, catalog_rows)
    added = update_sitemap(["prompt-" + row["id"] + ".html" for row in catalog_rows] + [c["file"] for c in cols] + ["explore.html", "prompt-packs/index.html", "favourites.html"])

    buckets = {}
    formats = {}
    for prompt in prompts:
        buckets[prompt["bucket"]] = buckets.get(prompt["bucket"], 0) + 1
        formats[prompt["kind"]] = formats.get(prompt["kind"], 0) + 1
    print("new prompts", len(prompts), "buckets", buckets, "formats", formats)
    print("library size", len(catalog_rows))
    print("sitemap urls added", added)
    # original bucket guess is printed by the caller from ids
    life = {"gift", "weekend", "food", "memories", "museum", "money", "priceless", "tiffin", "party", "getaway", "speech", "phones", "rentbuy", "birthday", "dog"}
    print("original life/work/business/learn", len(life), 2, 2, 1)


def build_kai_bank():
    """Build the 1,000-prompt bank. Does not rewrite the hand-built prompt pages."""
    import importlib.util
    path = Path(__file__).with_name("build_kai.py")
    spec = importlib.util.spec_from_file_location("build_kai", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.main()


if __name__ == "__main__":
    import sys
    if "--kai" in sys.argv:
        build_kai_bank()
    else:
        main()
