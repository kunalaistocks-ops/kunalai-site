#!/usr/bin/env python3
"""Pictures, video and drawn visuals for the news pages.

Every story gets something to look at, in this order:
  1. what the Desk chose, first item in `media` first: a photo, a short silent clip, a video, or a drawn visual
  2. the story's own chart (`figure`) or steps (`steps`)
  3. the number in the headline, drawn large
  4. a plain drawing for the section
Nothing is borrowed: an item without a licence on the list, a credit, a source address and alt text is left out.
Photos are cut to two sizes in /media/, so the reader's phone never waits for another website.
"""
from __future__ import annotations

import hashlib
import html
import io
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = "media"
WIDTHS = (480, 800, 1280)  # a thumbnail, a phone, a desktop
# Whole names only: "CC BY-NC" (no business use) and "CC BY-ND" (no cropping) must never pass as "CC BY".
LICENCES = re.compile(r"(?:Made for kunalai\.in|Kunal's own|Public domain|CC0(?: 1\.0)?|CC BY(?:-SA)?(?: [1-4]\.\d)?|GODL-India|Unsplash licence|Pexels licence|Press handout|Official embed|Written permission)(?:, .*)?")
BLANK = "data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="
DRAWN = ("chart", "steps", "number")
YT = re.compile(r"(?:youtube(?:-nocookie)?\.com/(?:watch\?v=|embed/|shorts/)|youtu\.be/)([\w-]{11})(?![\w-])")
CHANNEL = "UCZlE8NNVTihDtUdIuWftEhg"  # What the AI!? with Kunal Mukherjee
E = lambda t: re.sub(r"\bRs (?=\d)", "Rs\u00a0", html.escape(str(t)))


def yt_id(url):
    m = YT.search(str(url or ""))
    return m.group(1) if m else None


def problem(m):
    """Why a media item cannot be shown, or an empty string."""
    kind = m.get("type")
    if kind in DRAWN:
        return ""
    if kind not in ("image", "gif", "video", "embed"):
        return "unknown type"
    if not LICENCES.fullmatch(str(m.get("licence", ""))):
        return "no licence on the list"
    if not m.get("credit") or not m.get("alt"):
        return "no credit or alt text"
    if not str(m.get("source_url", "")).startswith("https://") and m.get("licence") not in ("Made for kunalai.in", "Kunal's own"):
        return "no source address"
    if kind == "embed" and not yt_id(m.get("url")):
        return "not a YouTube address"
    if kind in ("gif", "video") and not (str(m.get("url", "")).split("?")[0].endswith(".mp4") and m.get("poster")):
        return "a clip needs an mp4 file and a poster"
    return ""


def fetch(url):
    url = str(url)
    if url.startswith("https://"):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; site-build)"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read(30_000_000)
    p = (ROOT / url.lstrip("/")).resolve()
    if ROOT not in p.parents:
        raise ValueError("outside the site folder")
    return p.read_bytes()


def cut(url, widths=WIDTHS):
    """One photo in the sizes the page needs. The name comes from the file itself, so a photo used twice is stored once."""
    from PIL import Image, ImageOps
    raw = fetch(url)
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB")
    name = hashlib.sha256(raw).hexdigest()[:12]
    (ROOT / OUT).mkdir(exist_ok=True)
    made = []
    for w in widths:
        w = min(w, im.width)
        if made and made[-1][0] == w:
            continue
        h = round(im.height * w / im.width)
        p = ROOT / OUT / f"{name}-{w}.webp"
        if not p.exists():
            im.resize((w, h), Image.LANCZOS).save(p, "WEBP", quality=66, method=6)
        made.append((w, h, f"/{OUT}/{p.name}"))
    return made


def prepare(item):
    """Check the item's media and make the files. A bad item is left out and the log says why. The story still runs."""
    good = []
    widths = WIDTHS[:2] if item.get("label") == "Brief" else WIDTHS
    for m in item.get("media") or []:
        why = problem(m)
        m = dict(m)
        if not why:
            try:
                if m["type"] == "image":
                    m["files"] = cut(m["url"], widths)
                elif m["type"] in ("gif", "video"):
                    m["files"] = cut(m["poster"])
            except Exception as err:  # a missing photo must never stop the news
                why = f"file not usable: {type(err).__name__}"
        if why:
            print(f"::warning::visual left out ({why}): {item.get('headline')}")
        else:
            good.append(m)
    item["media"] = good
    return item


# ---------- Drawn visuals ----------
NUMBER = [r"(?P<u>Rs|\$|₹)\s?(?P<n>\d[\d,.]*\d|\d)(?:\s(?P<v>lakh crore|crore|lakh|million|billion))?", r"(?P<n>\d+(?:\.\d+)?%)", r"(?P<n>\d[\d,.]*\d|\d)\s(?P<v>lakh crore|crore|lakh|million|billion)",
          r"\bages (?P<n>\d+ to \d+)", r"(?P<n>\b(?!(?:19|20)\d\d\b)\d{3,}\b)"]


def number_in(item):
    """The main number of a story: the one the Desk set, or the first clear one in the headline."""
    n = item.get("number")
    if isinstance(n, dict) and n.get("value"):
        return str(n["value"]), str(n.get("unit") or "")
    for pat in NUMBER:
        m = re.search(pat, item.get("headline", ""))
        if m:
            g = m.groupdict()
            u, v = g.get("u") or "", g.get("v") or ""
            return (u if u in "$₹" else "") + g["n"].rstrip(",."), " ".join(x for x in (("Rs" if u == "Rs" else ""), v) if x)
    return None


def draw_number(item):
    v, unit = number_in(item)
    rs = unit.startswith("Rs")
    unit = unit[2:].strip() if rs else unit
    size = "l" if len(v) <= 4 else "m" if len(v) <= 6 else "s"
    return f'<span class="v-num v-{size}">{"<i>Rs</i>" if rs else ""}<b>{E(v)}</b>{f"<i>{E(unit)}</i>" if unit else ""}</span>'


def draw_chart(f):
    top = max(float(r["value"]) for r in f["rows"]) or 1
    return f'<span class="v-ch"><span class="v-t">{E(f["title"])}</span>' + "".join(
        f'<span class="v-r"><span>{E(r["label"])}</span><b>{E(r["show"])}</b><span class="v-b"><i style="width:{max(1.2, 100 * float(r["value"]) / top):.1f}%"></i></span></span>' for r in f["rows"][:4]) + "</span>"


TICK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>'


def draw_steps(st):
    return f'<span class="v-st"><b>{E(st["title"])}</b>' + "".join(f"<span>{TICK}<em>{E(x)}</em></span>" for x in st["items"][:6]) + "</span>"


ICONS = {
    "Work": '<path d="M4 8h16v11H4zM9 8V5h6v3M4 13h16"/>',
    "Business": '<path d="M4 20V10l5 3V9l5 3V6l6 4v10zM8 17h1M13 17h1M17 17h1"/>',
    "Money": '<path d="M4 9.5 12 5l8 4.5zM6 12v5M10 12v5M14 12v5M18 12v5M4 19.5h16"/>',
    "Life and family": '<path d="m4 11 8-6.5 8 6.5v9H4zM10 20v-5.5h4V20"/>',
}


def draw_icon(item):
    return f'<svg class="v-ic" viewBox="0 0 24 24" aria-hidden="true">{ICONS.get(item.get("section"), ICONS["Work"])}</svg>'


def drawn(item, want=None):
    f, st = item.get("figure") or {}, item.get("steps") or {}
    order = ([want] if want else []) + ["chart", "steps", "number"]
    for k in order:
        if k == "chart" and f.get("rows"):
            return "chart", draw_chart(f)
        if k == "steps" and st.get("items"):
            return "steps", draw_steps(st)
        if k == "number" and number_in(item):
            return "number", draw_number(item)
    return "icon", draw_icon(item)


# ---------- What a page shows ----------
PLAY = '<span class="v-play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z"/></svg></span>'


def img(m, sizes, eager=False, alt=None):
    f = m["files"]
    focus = f' style="object-position:{E(m["focus"])}"' if re.fullmatch(r"\d{1,3}% \d{1,3}%", str(m.get("focus") or "")) else ""
    big = f[-1]
    return (f'<img src="{f[0][2]}" srcset="{", ".join(f"{p} {w}w" for w, h, p in f)}" sizes="{sizes}" width="{big[0]}" height="{big[1]}" alt="{E(m["alt"] if alt is None else alt)}"'
            f'{focus} {"fetchpriority=\"high\"" if eager else "loading=\"lazy\" decoding=\"async\""}>')


def lead_of(item):
    return next((m for m in item.get("media") or [] if m.get("files") or m["type"] in DRAWN or m["type"] == "embed"), None)


def card(item, sizes, eager=False, square=False):
    """The picture on a card. It is decoration beside the headline link, so screen readers skip it."""
    m = lead_of(item)
    if square and m and m["type"] == "embed" and number_in(item):
        m = None  # a square cuts through the words on a video's cover, so a small tile shows the number
    if m and m["type"] not in DRAWN and (m.get("files") or m["type"] == "embed"):
        pic = img(m, sizes, eager, "") if m.get("files") else cover(yt_id(m["url"]))
        return f'<span class="v v-photo">{"" if m.get("files") else draw_icon(item)}{pic}{PLAY if m["type"] in ("embed", "video") else ""}</span>'
    kind, art = drawn(item, m["type"] if m else None)
    return f'<span class="v v-draw v-{kind} t{1 if kind in ("number", "icon") else 0}">{art}</span>'


def quiet_card(item, sizes, eager=False):
    """Homepage visual: a photograph when one exists, otherwise a quiet editorial panel."""
    photo = first_photo(item)
    if photo and photo.get("files"):
        return f'<span class="v v-photo">{img(photo, sizes, eager, "")}</span>'
    lead = lead_of(item)
    if lead and lead.get("files"):
        return f'<span class="v v-photo">{img(lead, sizes, eager, "")}</span>'
    if lead and lead.get("type") == "embed" and lead.get("url"):
        return f'<span class="v v-photo">{cover(yt_id(lead["url"]))}</span>'
    return ""


def credit(m):
    c = f'<a href="{html.escape(m["source_url"])}" target="_blank" rel="noopener">{E(m["credit"])}</a>' if str(m.get("source_url", "")).startswith("https://") else E(m["credit"])
    return f"{c}, {licence(m['licence'])}" if m["licence"] not in ("Official embed",) else c


def licence(name):
    """The licence, linked to its own text where Creative Commons has one. Their terms ask for that link."""
    d = re.match(r"CC BY(-SA)? ([1-4]\.\d)", name)
    return f'<a href="https://creativecommons.org/licenses/by{(d.group(1) or "").lower()}/{d.group(2)}/" target="_blank" rel="noopener license">{E(name)}</a>' if d else E(name)


def still(e):
    """The drawing beside a prediction when no clip has been approved: its own deadline year."""
    return f'<span class="v v-draw v-number v-still" aria-hidden="true"><span class="v-num v-l"><i>Deadline</i><b>{E(e["deadline"][:4])}</b></span></span>'


def first_photo(item):
    """The photo at the top of a story: the lead, or the first one when the card opens with the chart."""
    m = lead_of(item)
    if m and m["type"] in ("chart", "number"):
        m = next((x for x in item["media"] if x["type"] == "image"), None)
    return m if m and m["type"] == "image" else None


def big_photo(item):
    m = first_photo(item)
    if not m:
        return ""
    return (f'<figure class="x-pic">{img(m, "(min-width:1240px) 1160px, (min-width:660px) 100vw, 68vw", True)}'
            f'<figcaption>{E(m.get("caption") or m["alt"])} <span>{credit(m)}</span></figcaption></figure>')


def big_drawn(item):
    """The drawn visual at full size, when the story opens with one."""
    m = lead_of(item)
    if m and m["type"] not in DRAWN:
        return ""
    kind, art = drawn(item, m["type"] if m else None)
    if kind in ("icon", "chart"):  # the chart is shown in full, with its title and source, in the story
        return ""
    return f'<figure class="x-pic x-drawn"><span class="v v-draw v-{kind} t0">{art}</span><figcaption>Drawn from the facts in this story. {E((item.get("steps") or {}).get("note") or "") if kind == "steps" else ""}</figcaption></figure>'


def cover(vid):
    """The video's own cover from YouTube, so the picture never promises something the video does not show."""
    p = f"/{OUT}/yt/{vid}.webp"
    if (ROOT / p.lstrip("/")).exists():
        return f'<img src="{p}" width="800" height="450" alt="" loading="lazy" decoding="async">'
    return (f'<img src="https://i.ytimg.com/vi/{vid}/hq720.jpg" width="1280" height="720" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" '
            f"onerror=\"this.onerror=null;this.src='https://i.ytimg.com/vi/{vid}/hqdefault.jpg'\">")


def player(m):
    """A YouTube video that loads nothing from YouTube until the reader presses play."""
    vid = yt_id(m["url"])
    pic = draw_icon({}) + cover(vid)
    return (f'<a class="v v-photo x-play" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener" data-yt="{vid}" data-title="{E(m.get("title") or m["alt"])}" '
            f'aria-label="Play video: {E(m.get("title") or m["alt"])}">{pic}{PLAY}</a>')


def video_figure(m):
    return (f'<figure class="x-vid">{player(m)}<figcaption><b>{E(m.get("title") or m["alt"])}</b> {E(m.get("caption") or "")} '
            f'<span>{E(m["credit"])}, on YouTube</span></figcaption></figure>')


def rest(item):
    """Everything after the lead visual, for the middle of a story."""
    m0, out = first_photo(item), []
    for m in item.get("media") or []:
        if m["type"] == "embed":
            out.append(video_figure(m))
        elif m is not m0 and m["type"] == "image":
            out.append(f'<figure class="x-pic x-in">{img(m, "(min-width:1000px) 640px, 100vw")}<figcaption>{E(m.get("caption") or m["alt"])} <span>{credit(m)}</span></figcaption></figure>')
    return "".join(out)


def loop(m):
    """A short silent clip that plays only while it is on screen. The reader can pause it."""
    f = m["files"][-1]
    return (f'<div class="x-loop"><video muted loop playsinline preload="none" poster="{f[2]}" width="{f[0]}" height="{f[1]}" data-src="{html.escape(m["url"])}" aria-hidden="true"></video><p class="x-sr">{E(m["alt"])}</p>'
            f'<button type="button" class="x-pp" aria-label="Play the clip"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="pl" d="M8 5.5v13l11-6.5z"/><path class="pa" d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z"/></svg></button></div>')


def watch(e):
    """The official videos that belong to today's stories and briefs."""
    out = []
    for it in ([e["daily_one"]] if e.get("daily_one") else []) + e["stories"] + e["briefs"]:
        out += [(m, it) for m in it.get("media") or [] if m["type"] == "embed"]
    return sorted(out, key=lambda x: not x[0].get("feature"))[:5]  # the Desk can choose the large one


def credits(e):
    rows, seen = [], set()
    for it in ([e["daily_one"]] if e.get("daily_one") else []) + e["stories"] + e["briefs"]:
        for m in it.get("media") or []:
            if m.get("files") and m["type"] == "image" and m["files"][0][2] not in seen:
                seen.add(m["files"][0][2])
                rows.append(f'<li>{E(m.get("caption") or m["alt"])} {credit(m)}</li>')
    return "".join(rows)


# ---------- Kunal's own shorts ----------
def clean_title(t):
    return re.sub(r"\s*#\w+", "", t).strip()


def parse_channel(xml):
    out = []
    for x in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        vid, title, date = (re.search(p, x) for p in (r"<yt:videoId>([\w-]{11})<", r"<title>(.*?)</title>", r"<published>(\d{4}-\d\d-\d\d)"))
        if vid and title:
            out.append({"id": vid.group(1), "title": clean_title(html.unescape(title.group(1))), "date": date.group(1) if date else ""})
    return out


def shorts(limit=8):
    """His newest shorts from the channel's public feed. If it cannot be read, the last list stays."""
    keep = ROOT / "data" / "shorts.json"
    rows = json.loads(keep.read_text(encoding="utf-8")) if keep.exists() else []
    if not os.environ.get("KUNALAI_PREVIEW"):
        try:
            new = parse_channel(fetch(f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}").decode("utf-8"))
            if new:
                rows = new[:limit]
                keep.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        except Exception as err:
            print(f"::warning::shorts not refreshed, keeping the last list: {type(err).__name__}")
    return [r for r in rows if re.fullmatch(r"[\w-]{11}", str(r.get("id")))][:limit]


def short_cover(vid):
    """The upright cover at full size, cut to 540 pixels. YouTube's everyday covers are 200 pixels wide for an upright video, too soft for a phone."""
    p = ROOT / OUT / "shorts" / f"{vid}.webp"
    if not p.exists() and not os.environ.get("KUNALAI_PREVIEW"):
        try:
            from PIL import Image
            im = Image.open(io.BytesIO(fetch(f"https://i.ytimg.com/vi/{vid}/oar2.jpg"))).convert("RGB")
            p.parent.mkdir(parents=True, exist_ok=True)
            im.resize((540, round(im.height * 540 / im.width)), Image.LANCZOS).save(p, "WEBP", quality=74, method=6)
        except Exception as err:
            print(f"::warning::short cover not made for {vid}: {type(err).__name__}")
    return f"/{OUT}/shorts/{vid}.webp" if p.exists() else ""


def short_tile(r, n=0):
    p = short_cover(r["id"])
    # Without our own copy, the middle of the large wide cover is twice as sharp as the standard one.
    pic = (f'<img src="{p}" width="540" height="960" alt="" loading="lazy" decoding="async">' if p else
           f'<img src="https://i.ytimg.com/vi/{r["id"]}/hq720.jpg" width="1280" height="720" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer">')
    if n > 2:  # tiles past the edge of a phone load as the row slides, so the first load stays light
        pic = pic.replace('src="', f'src="{BLANK}" data-late="', 1).replace(' loading="lazy"', "") + f"<noscript>{pic}</noscript>"
    return (f'<li><a class="x-sh x-play" href="https://www.youtube.com/shorts/{r["id"]}" target="_blank" rel="noopener" data-yt="{r["id"]}" data-title="{E(r["title"])}">'
            f'<span class="v">{pic}{PLAY}</span><b>{E(r["title"])}</b></a></li>')


def small(item):
    """What a search result shows beside its words: a photo's address, or a small drawing."""
    m = lead_of(item)
    if m and m["type"] == "image" and m.get("files"):
        return {"i": m["files"][0][2], "f": m.get("focus") or ""}
    kind, art = drawn(item, m["type"] if m and m["type"] in DRAWN else None)
    return {"a": f'<span class="v v-draw v-{kind} t{1 if kind in ("number", "icon") else 0}">{art}</span>'}
