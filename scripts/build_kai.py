#!/usr/bin/env python3
"""Build static pages for Kunal's 1,000-prompt bank.

The hand-built prompt-*.html pages are left untouched. Run:
  python scripts/build_prompts.py --kai
"""
import html
import json
import re
from collections import defaultdict
from pathlib import Path

from PIL import Image

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kr_shell import apply_shell  # shared header, footer, fonts and stylesheet

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "kai-prompts.json"
IMG_DIR = ROOT / "images" / "kai"
PAGE_DIR = ROOT / "kai"

BUCKETS = [
    ("Family & Parenting", "family", 11, "Family"),
    ("Work & Career", "work", 12, "Work"),
    ("Business & Entrepreneurship", "biz", 13, "Business"),
    ("Shopping & Gifting", "shop", 14, "Shopping"),
    ("Travel & Experiences", "travel", 15, "Travel"),
    ("Money & Finance", "money", 16, "Money"),
    ("Food & Kitchen", "food", 17, "Food"),
    ("Learning & Creativity", "learn", 18, "Learn"),
    ("Home & Everyday Living", "home", 19, "Home"),
    ("Health & Wellbeing", "health", 20, "Health"),
    ("Relationships & Celebrations", "relate", 21, "Relationships"),
    ("Personal Growth & Life Decisions", "growth", 22, "Growth"),
]
BUCKET_SLUG = {name: slug for name, slug, _n, _short in BUCKETS}
HAND_CAT = {
    "gifts": "shop", "family": "family", "food": "food", "weekends": "travel",
    "money": "money", "work": "work", "business": "biz", "home": "home", "learn": "learn",
}

# One existing, topic-matched photo per subcategory. Files already live in images/prompts.
PHOTOS = {
    "Homework rescue": "1434030216411-0b793f4b4173",
    "Maths practice": "1503676260728-1c00da094a0b",
    "Reading fluency": "1481627834876-b7833e8f5570",
    "Science experiments": "1513364776144-60967b0f800f",
    "School presentations": "1600880292089-90a7e086ee0c",
    "Screen-time agreements": "1516321318423-f06f85e504b3",
    "Sibling conflict": "1543269865-cbf427effbad",
    "Birthday activities": "1530103862676-de8c9debad1d",
    "Family traditions": "1511895426328-dc8714191300",
    "Confidence building": "1523240795612-9a054b0db644",
    "Exam revision": "1509062522246-3755977927d7",
    "Pocket money lessons": "1579621970795-87facc2f976d",
    "Inbox triage": "1499750310107-5fef28a66643",
    "Meeting preparation": "1552664730-d307ca884978",
    "Meeting follow-up": "1486312338219-ce68d2c6f44d",
    "Salary negotiation": "1600880292203-757bb62b4baf",
    "Interview preparation": "1551836022-d5d88e9218df",
    "Career transition": "1469854523086-cc02fe5d8800",
    "Performance review": "1497215728101-856f4ea42174",
    "Presentation design": "1516321497487-e288fb19713f",
    "Delegation": "1553877522-43269d4ea984",
    "Difficult feedback": "1542744173-8e7e53415bb0",
    "Weekly prioritisation": "1497366754035-f200968a6e72",
    "Validate a business idea": "1477959858617-67f85cf4f1df",
    "Interview customers": "1573496359142-b8d87734a5a2",
    "Map competitors": "1460925895917-afdab827c52f",
    "Design a pricing offer": "1526304640581-d334cdbbf45e",
    "Create a landing page brief": "1556742049-0cfed4f6a45d",
    "Improve conversion": "1555529669-e69e7aa0ba9a",
    "Plan customer retention": "1445205170230-053b83016050",
    "Build a sales pipeline": "1552581234-26160f608093",
    "Audit marketing spend": "1490481651871-ab68de25d43d",
    "Plan a product launch": "1530789253388-582c481c54b0",
    "Compare alternatives": "1512941937669-90a1b58e7e9c",
    "Check whether a sale is genuine": "1556742502-ec7c0e9f34b1",
    "Find a meaningful gift": "1513885535751-8b9238bd345a",
    "Evaluate total ownership cost": "1579621970563-ebec7560ff3e",
    "Check return policies": "1472851294608-062f824d29cc",
    "Build a buying shortlist": "1464226184884-fa280b87c399",
    "Find repair alternatives": "1586023492125-27b2c045efd7",
    "Draft a refund request": "1554224154-26032ffc0d07",
    "Plan a purchase budget": "1554224155-6726b3ff858f",
    "Build an itinerary": "1475503572774-15a45e5d60b9",
    "Compare destinations": "1501785888041-af3ef285b470",
    "Estimate trip costs": "1507525428034-b723cf961d3e",
    "Find unusual experiences": "1506905925346-21bda4d32df4",
    "Plan a packing list": "1474487548417-781cb71495f3",
    "Design a rainy-day backup": "1470071459604-3b5ec3a7fe05",
    "Choose accommodation": "1560448204-e02f11c3d0e2",
    "Plan local transport": "1543466835-00a7907e9de1",
    "Create a food trail": "1414235077428-338989a2e8c0",
    "Audit recurring expenses": "1454165804606-c3d57bc86b40",
    "Build a monthly budget": "1484480974693-6ca0a78fb36b",
    "Explain investment risks": "1527631746610-bca00a040d60",
    "Compare loan costs": "1560184897-ae75f418493e",
    "Plan an emergency fund": "1512917774080-9991f1c4c750",
    "Review insurance questions": "1524758631624-e2822e304c36",
    "Model a savings goal": "1497366216548-37526070297c",
    "Prepare tax documents": "1455390582262-044cdead277a",
    "Plan a retirement scenario": "1488646953014-85cb44e25828",
    "Plan weekly dinners": "1585937421612-70a008356fbe",
    "Build a grocery list": "1504674900247-0877df9cc836",
    "Prepare make-ahead meals": "1482049016688-2d3e1b311543",
    "Use leftover ingredients": "1547592166-23ac45744acd",
    "Plan packed lunches": "1606491956689-2ea866880c84",
    "Design a festive menu": "1513201099705-a9746e1e201f",
    "Compare grocery costs": "1605640840605-14ac1855827b",
    "Adapt favourite recipes": "1567620905732-2d1ec7ab7445",
    "Create a learning sprint": "1522202176988-66273c2fd55f",
    "Design practice exercises": "1511379938547-c1f69419868d",
    "Explain difficult concepts": "1512820790803-83ca734da794",
    "Build a portfolio project": "1485846234645-a62644f84728",
    "Create a quiz": "1505373877841-8d25f7d46678",
    "Plan a creative challenge": "1460661419201-fd4cecdf8a8b",
    "Develop a story": "1457369804613-52c61a468e7d",
    "Review progress": "1456513080510-7bf3a84b82f8",
    "Redesign a space": "1505691938895-1758d7feb511",
    "Create an organisation system": "1516627145497-ae6968895b74",
    "Plan a maintenance checklist": "1587654780291-39c9404d746b",
    "Compare purchase options": "1493809842364-78817add7ffb",
    "Reduce waste": "1492684223066-81342ee5ff30",
    "Design a cleaning routine": "1506784983877-45594efa4cbe",
    "Plan a low-cost makeover": "1529156069898-49953e39b3ac",
    "Prepare questions for a clinician": "1576091160399-112ba8d25d1d",
    "Build a gentle activity routine": "1524178232363-1fb2b075b655",
    "Create a sleep diary": "1490750967868-88aa4486c946",
    "Plan a stress-management routine": "1511578314322-379afb476865",
    "Organise health records": "1576091160550-2173dba999ef",
    "Review everyday habits": "1488521787991-ed7bbaae773c",
    "Plan a meaningful celebration": "1528605248644-14dd04022da1",
    "Write a personal message": "1513475382585-d06e58bcb0e0",
    "Design a shared experience": "1517245386807-bb43f82c33c4",
    "Create a memory keepsake": "1581579438747-1dc8d17bbce4",
    "Prepare a thoughtful conversation": "1511285560929-80b456fea0bc",
    "Plan a low-stress gathering": "1631815588090-d4bfec5b1ccb",
    "Clarify priorities": "1521737604893-d14cc237f11d",
    "Compare possible paths": "1556761175-5973dc0f32e7",
    "Build a 30-day action plan": "1556761175-4b46a572b786",
    "Review progress and obstacles": "1557804506-669a67965ba0",
    "Design a personal experiment": "1476703993599-0035a21b17a9",
}

GUARD_CHILD = "Safeguard: do not paste school IDs, full names of other children, or medical details. Keep a parent in the loop."
GUARD_MONEY = "Safeguard: never paste passwords, OTPs, card numbers or full account numbers. Amounts are enough. This is guidance, not financial advice."
GUARD_HEALTH = "Safeguard: this helps you organise questions and paperwork. It is not a diagnosis or a treatment plan. See a doctor for medical decisions. Do not paste medical record numbers."
GUARD_LEGAL = "Safeguard: this is not legal advice. Use it to prepare questions, then see a qualified professional before you sign or file anything."

LABELS = {
    "describe the current situation": "Your situation",
    "what success looks like": "What success looks like",
    "time, budget, location and relevant preferences": "Constraints",
}

BANNED = ("\u2014", "\u2013", "Gemini", "Google", "CMO", "Times Network")


def slug(name):
    text = name.lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def guards_for(item):
    blob = (item["subcategory"] + " " + item["title"]).lower()
    out = []
    if item["bucket"] == "Family & Parenting":
        out.append(GUARD_CHILD)
    moneyish = item["bucket"] == "Money & Finance" or any(
        word in blob for word in ("money", "budget", "loan", "tax", "invest", "insurance", "savings", "salary")
    )
    if moneyish:
        out.append(GUARD_MONEY)
    if item["bucket"] == "Health & Wellbeing" or any(word in blob for word in ("health", "clinician", "sleep", "medicine")):
        out.append(GUARD_HEALTH)
    if any(word in blob for word in ("legal", "lawyer", "contract", "lease", "court", "tax")):
        out.append(GUARD_LEGAL)
    return out


def scan(prompts):
    blob = "\n".join(p["title"] + "\n" + p["prompt"] + "\n" + p["subcategory"] for p in prompts)
    for term in BANNED:
        if term in ("\u2014", "\u2013"):
            if term in blob:
                raise SystemExit("banned dash in the KAI bank")
        elif re.search(r"\b" + re.escape(term) + r"\b", blob):
            raise SystemExit("banned term in the KAI bank: " + term)
    secret = re.compile(r"\b(passwords?|otps?|account numbers?)\b", re.I)
    flagged = []
    for item in prompts:
        if secret.search(item["title"] + " " + item["prompt"]):
            flagged.append(item["id"])
    if flagged:
        raise SystemExit("prompts ask for secrets: " + ", ".join(flagged[:12]))


def make_images(subs):
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    missing = [s for s in subs if s not in PHOTOS]
    if missing:
        raise SystemExit("no photo mapped for: " + ", ".join(missing))
    used = [PHOTOS[s] for s in subs]
    if len(used) != len(set(used)):
        dupes = [i for i in used if used.count(i) > 1]
        raise SystemExit("duplicate photo assignment: " + ", ".join(sorted(set(dupes))))
    for sub in subs:
        src = ROOT / "images" / "prompts" / (PHOTOS[sub] + ".jpg")
        dest = IMG_DIR / (slug(sub) + ".webp")
        if not src.exists():
            raise SystemExit("missing source photo " + str(src))
        if dest.exists() and dest.stat().st_size > 4000:
            continue
        im = Image.open(src).convert("RGB")
        im.thumbnail((960, 720))
        im.save(dest, "WEBP", quality=62, method=4)


def header():
    return """<header><div class="wrap bar"><a class="brand" href="../index.html">kunalai<b>.</b>in</a><form class="search" action="../explore.html"><input name="q" aria-label="Find prompts" placeholder="Find prompts for anything…"><button aria-label="Search">→</button></form><nav class="nav"><a href="../explore.html">Explore</a><a href="../prompt-packs/">Prompt Packs</a><a href="../favourites.html">♡ Saved</a><a href="../about.html">About</a></nav></div></header>"""


def footer():
    return """<footer><div class="wrap"><span>© 2026 kunalai.in</span><nav><a href="../explore.html">All prompts</a><a href="../prompt-packs/">Prompt Packs</a><a href="../about.html">About</a></nav></div></footer>"""


def write_pages(prompts):
    by_sub = defaultdict(list)
    by_bucket = defaultdict(list)
    for item in prompts:
        by_sub[item["subcategory"]].append(item)
        by_bucket[item["bucket"]].append(item)
    PAGE_DIR.mkdir(parents=True, exist_ok=True)
    for item in prompts:
        mates = [p for p in by_sub[item["subcategory"]] if p["id"] != item["id"]]
        if len(mates) < 4:
            mates += [p for p in by_bucket[item["bucket"]] if p["id"] != item["id"] and p not in mates]
        mates = mates[:4]
        fields = re.findall(r"\[([^\]]+)\]", item["prompt"])
        field_html = []
        for field in fields:
            label = LABELS.get(field, field[:1].upper() + field[1:])
            field_html.append(
                "<label>" + html.escape(label) + "</label>"
                + '<input class="field" data-field="' + html.escape(field, quote=True)
                + '" placeholder="' + html.escape(field, quote=True) + '">'
            )
        guard_html = "".join('<div class="guard">' + html.escape(g) + "</div>" for g in guards_for(item))
        related = []
        for mate in mates:
            related.append(
                '<a href="' + mate["id"] + '.html"><img src="/images/kai/' + slug(mate["subcategory"])
                + '.webp" alt="' + html.escape(mate["title"], quote=True) + '" loading="lazy"><h3>'
                + html.escape(mate["title"]) + "</h3><p>" + html.escape(mate["subcategory"]) + "</p></a>"
            )
        payload = json.dumps({"prompt": item["prompt"]}, ensure_ascii=False)
        title = html.escape(item["title"])
        raw_desc = item["subcategory"] + ". " + item["title"]
        raw_desc = raw_desc.rstrip(".") + ". A free prompt by Kunal Mukherjee. Copy it into ChatGPT or Claude."
        if len(raw_desc) > 160:
            raw_desc = raw_desc[:157].rsplit(" ", 1)[0].rstrip(".,;:") + "."
        desc = html.escape(raw_desc, quote=True)
        page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | kunalai.in</title><link rel="canonical" href="https://kunalai.in/kai/{pid}.html"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="description" content="{desc}"><meta property="og:type" content="website"><meta property="og:site_name" content="kunalai.in"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="https://kunalai.in/kai/{pid}.html"><meta property="og:image" content="https://kunalai.in/images/kai/{img}.webp"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{desc}"><meta name="twitter:image" content="https://kunalai.in/images/kai/{img}.webp"><link href="https://fonts.bunny.net/css?family=plus-jakarta-sans:400,500,600,700,800" rel="stylesheet"><link rel="stylesheet" href="kai.css"><link rel="stylesheet" href="/site.css"></head><body>{header}<main class="detail"><div class="mimg"><img src="/images/kai/{img}.webp" alt="{alt}"></div><div><div class="mk">{sub}</div><h1>{title}</h1>{fields}{guard}<div class="phead"><b>Your prompt</b></div><div class="prompt" id="pbox"></div><div class="cta"><button class="btn" id="copy" type="button">Copy prompt</button><a href="#" data-ai="gpt">Open in ChatGPT</a><a href="#" data-ai="claude">Open in Claude</a></div><p class="hint">Fill the fields and the prompt updates. Empty fields stay as placeholders.</p></div></main><section class="related"><h2>You might also like</h2><div class="collection-grid">{related}</div></section>{footer}<script type="application/json" id="kai-data">{payload}</script><script src="page.js"></script></body></html>""".format(
            title=title,
            pid=item["id"],
            desc=desc,
            header=header(),
            img=slug(item["subcategory"]),
            alt=html.escape(item["subcategory"], quote=True),
            sub=html.escape(item["bucket"] + " · " + item["subcategory"]),
            fields="".join(field_html),
            guard=guard_html,
            related="".join(related),
            footer=footer(),
            payload=payload,
        )
        page = apply_shell(page, "kai/" + item["id"] + ".html")
        (PAGE_DIR / (item["id"] + ".html")).write_text(page, encoding="utf-8")


def write_catalog(prompts):
    rows = []
    for item in prompts:
        rows.append(
            "{id:" + json.dumps(item["id"])
            + ",t:" + json.dumps(item["title"], ensure_ascii=False)
            + ",b:" + json.dumps(BUCKET_SLUG[item["bucket"]])
            + ",sub:" + json.dumps(item["subcategory"], ensure_ascii=False)
            + ",img:" + json.dumps(slug(item["subcategory"]))
            + "}"
        )
    text = "window.KAI=[" + ",".join(rows) + "];\n"
    (ROOT / "data" / "kai-catalog.js").write_text(text, encoding="utf-8")


def hand_cards():
    text = (ROOT / "explore.html").read_text(encoding="utf-8")
    pat = re.compile(
        r'\{id:"([^"]+)",t:(?:"([^"]*)"|\[\"([^"]*)\",\"[^"]*\"\]),s:"([^"]*)",img:"([^"]+)",ar:"[^"]*",r:"[^"]*",cat:"([^"]+)"'
    )
    rows = []
    for match in pat.finditer(text[text.find("const CARDS="):text.find("const PRODUCTS=")]):
        rows.append({
            "id": match.group(1),
            "t": match.group(2) or match.group(3),
            "s": match.group(4),
            "img": match.group(5),
            "cat": match.group(6),
        })
    if len(rows) < 100:
        raise SystemExit("expected 100 hand-built cards, found " + str(len(rows)))
    return rows


def write_collections(prompts, hands):
    by_bucket = defaultdict(list)
    for item in prompts:
        by_bucket[item["bucket"]].append(item)
    by_sub = defaultdict(list)
    for item in prompts:
        by_sub[(item["bucket"], item["subcategory"])].append(item)
    hands_by = defaultdict(list)
    for card in hands:
        slug_b = HAND_CAT.get(card["cat"])
        if slug_b:
            hands_by[slug_b].append(card)

    cards = []
    for name, bslug, num, _short in BUCKETS:
        n = len(by_bucket[name]) + len(hands_by[bslug])
        cover = slug(by_sub[(name, next(p["subcategory"] for p in by_bucket[name]))][0]["subcategory"])
        # cover is the first subcategory's photo
        first_sub = by_bucket[name][0]["subcategory"]
        cover = slug(first_sub)
        cards.append(
            '<a href="/collection-' + str(num) + '.html"><img src="/images/kai/' + cover
            + '.webp" alt="' + html.escape(name, quote=True) + '" loading="lazy"><h3>'
            + html.escape(name) + "</h3><p>" + f"{n:,}" + " prompts</p></a>"
        )
        subs = []
        seen = []
        for item in by_bucket[name]:
            if item["subcategory"] not in seen:
                seen.append(item["subcategory"])
        for sub in seen:
            count = len(by_sub[(name, sub)])
            subs.append(
                '<a href="explore.html?bucket=' + bslug + "&sub=" + html.escape(sub, quote=True).replace(" ", "%20")
                + '"><img src="/images/kai/' + slug(sub) + '.webp" alt="' + html.escape(sub, quote=True)
                + '" loading="lazy"><h3>' + html.escape(sub) + "</h3><p>" + str(count)
                + (" prompt" if count == 1 else " prompts") + "</p></a>"
            )
        hand_html = ""
        if hands_by[bslug]:
            bits = []
            for card in hands_by[bslug]:
                bits.append(
                    '<a href="prompt-' + card["id"] + '.html"><img src="/images/prompts/' + card["img"]
                    + '.jpg" alt="' + html.escape(card["t"], quote=True) + '" loading="lazy"><h3>'
                    + html.escape(card["t"]) + "</h3><p>" + html.escape(card["s"]) + "</p></a>"
                )
            hand_html = '<h2>From the original library</h2><div class="collection-grid">' + "".join(bits) + "</div>"
        page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | kunalai.in</title><link rel="canonical" href="https://kunalai.in/collection-{num}.html"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="description" content="{n} prompts for {title}."><meta property="og:type" content="website"><meta property="og:site_name" content="kunalai.in"><meta property="og:title" content="{title}"><meta property="og:description" content="{n} prompts for {title}."><meta property="og:url" content="https://kunalai.in/collection-{num}.html"><meta property="og:image" content="https://kunalai.in/images/kai/{cover}.webp"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{n} prompts for {title}."><meta name="twitter:image" content="https://kunalai.in/images/kai/{cover}.webp"><link href="https://fonts.bunny.net/css?family=plus-jakarta-sans:400,500,600,700,800" rel="stylesheet"><link rel="stylesheet" href="kai/kai.css"><link rel="stylesheet" href="/site.css"></head><body>{header}<main class="wrap page"><h1>{title}</h1><p class="lead">{n} prompts. The original library is listed first, then each subcategory.</p>{hand}<h2>Subcategories</h2><div class="collection-grid">{subs}</div></main>{footer}</body></html>""".format(
            title=html.escape(name),
            num=num,
            n=f"{n:,}",
            cover=cover,
            header=header().replace("../", ""),
            footer=footer().replace("../", ""),
            hand=hand_html,
            subs="".join(subs),
        )
        page = apply_shell(page, "collection-" + str(num) + ".html")
        (ROOT / ("collection-" + str(num) + ".html")).write_text(page, encoding="utf-8")

    path = ROOT / "prompt-packs" / "index.html"
    text = path.read_text(encoding="utf-8")
    block = "<!-- KAI-COLLECTIONS -->" + "".join(cards)
    # The taxonomy group closes with </div></section></main> (see kr_shell.collections_restructure).
    if "<!-- KAI-COLLECTIONS -->" in text:
        text = re.sub(r"<!-- KAI-COLLECTIONS -->.*?</div></section></main>", lambda m: block + "</div></section></main>", text, count=1, flags=re.S)
    else:
        text = text.replace("</div></main>", block + "</div></main>", 1)
    path.write_text(text, encoding="utf-8")


EXPLORE_LIST = r'''function kaiAsCards(){
  return (window.KAI||[]).map(k=>({id:k.id,t:k.t,s:k.sub,img:k.img,kai:1,bucket:k.b,sub:k.sub,promise:k.sub,kw:k.t+" "+k.sub+" "+k.b,cat:k.b,r:"kai",ar:"4/3"}));
}
const HANDB={gifts:"shop",family:"family",food:"food",weekends:"travel",money:"money",work:"work",business:"biz",home:"home",learn:"learn"};
const BUCKETS=[["all","All","all"],["family","Family","family"],["work","Work","work"],["biz","Business","business"],["shop","Shopping","gifts"],["travel","Travel","weekends"],["money","Money","money"],["food","Food","food"],["learn","Learn","learn"],["home","Home","home"],["health","Health","some"],["relate","Relationships","family"],["growth","Growth","surprise"]];
function list(){
  let L=CARDS.concat(kaiAsCards());
  L=L.map(c=>({c,s:score(c,F.q)})).filter(o=>o.s>0);
  if(F.cat!=="all") L=L.filter(o=>(o.c.kai?o.c.bucket:(HANDB[o.c.cat]||""))===F.cat);
  if(F.sub) L=L.filter(o=>o.c.kai&&o.c.sub===F.sub);
  if(F.q) L.sort((a,b)=>b.s-a.s||((a.c.kai?1:0)-(b.c.kai?1:0)));
  else L.sort((a,b)=>(a.c.kai?1:0)-(b.c.kai?1:0));
  return L.map(o=>o.c);
}

/* ---------- Render ---------- */
function toast(m){const t=$("#toast");t.textContent=m;t.classList.add("show");clearTimeout(toast.t);toast.t=setTimeout(()=>t.classList.remove("show"),1700);}
function renderCats(){
  $("#cats").innerHTML=BUCKETS.map(([k,l,icon])=>`<button class="cat ${F.cat===k?"on":""}" data-cat="${k}"><svg viewBox="0 0 24 24">${ICON[icon]||ICON.all}</svg>${l}</button>`).join("");
  const sel=$("#kaiSub"); if(!sel) return;
  const subs=[...new Set((window.KAI||[]).filter(k=>F.cat==="all"||k.b===F.cat).map(k=>k.sub))].sort((a,b)=>a.localeCompare(b));
  if(F.sub && !subs.includes(F.sub)) F.sub="";
  sel.innerHTML='<option value="">All subcategories</option>'+subs.map(s=>`<option value="${esc(s)}"${F.sub===s?" selected":""}>${esc(s)}</option>`).join("");
}
function cardHTML(c,i){
  if(c.kai) return `<a class="card" href="kai/${c.id}.html" style="animation-delay:${Math.min(i,10)*40}ms">
   <div class="ph" style="aspect-ratio:4/3"><img src="/images/kai/${c.img}.webp" alt="${esc(c.t)}" loading="lazy" decoding="async"></div>
   <div class="ct">${esc(c.t)}</div><div class="cs">${esc(c.s)}</div></a>`;
  return `<div class="card" data-open="${c.id}" style="animation-delay:${Math.min(i,10)*40}ms" role="button" tabindex="0" aria-label="${esc(V(c.t))}">
   <div class="ph" style="aspect-ratio:${c.ar}"><img src="${IMG(c.img)}" alt="${esc(V(c.t))}" loading="lazy" decoding="async"></div>
   <button class="heart ${saved.has(c.id)?"on":""}" data-save="${c.id}" aria-label="Save">${HEART}</button>
   <div class="ct">${esc(V(c.t))}</div><div class="cs">${esc(c.s)}</div></div>`;
}
function renderGrid(){
  const L=list();
  const view=L.slice(0, shown);
  $("#grid").innerHTML=view.map(cardHTML).join("");
  const filtered=F.q||F.cat!=="all"||F.sub;
  const total=CARDS.length+(window.KAI?window.KAI.length:0);
  const noun=n=>n===1?"prompt":"prompts";
  $("#meta").innerHTML = filtered ? `<span><b>${L.length.toLocaleString("en-US")}</b> ${noun(L.length)}${F.q?` for "${esc(F.q)}"`:""}</span><button data-clear>Clear</button>` : `<span>${total.toLocaleString("en-US")} real-world prompts</span><span>${saved.size?`♥ ${saved.size} saved`:""}</span>`;
  $("#empty").innerHTML = L.length ? "" : `<div class="empty"><h3>Can't find your moment?</h3><p>Tell Kunal what you need. Explore another category or try a different search.</p>${reqForm(F.q)}</div>`;
  const more=$("#more");
  if(more) more.innerHTML = view.length<L.length ? `<button class="btn dark" type="button" data-more>Show more</button>` : "";
}
'''


def patch_explore():
    path = ROOT / "explore.html"
    text = path.read_text(encoding="utf-8")
    if "function kaiAsCards()" not in text:
        start = text.find("function list(){")
        end = text.find("const reqForm=", start)
        if start < 0 or end < 0:
            raise SystemExit("explore list block not found")
        text = text[:start] + EXPLORE_LIST + text[end:]
        text = text.replace('const F={cat:"all",q:""};', 'const F={cat:"all",q:"",sub:""}; let shown=24;', 1)
        text = text.replace(
            'if(d.cat){ if(d.cat==="surprise"){ surprise(); return; } F.cat=d.cat; renderCats(); renderGrid(); return; }',
            'if(d.more!==undefined){ shown+=24; renderGrid(); return; }\n  if(d.cat){ if(d.cat==="surprise"){ surprise(); return; } F.cat=d.cat; F.sub=""; shown=24; renderCats(); renderGrid(); return; }',
            1,
        )
        text = text.replace(
            'if(d.clear!==undefined){ F.q=""; F.cat="all"; $("#q").value=""; renderCats(); renderGrid(); return; }',
            'if(d.clear!==undefined){ F.q=""; F.cat="all"; F.sub=""; shown=24; $("#q").value=""; renderCats(); renderGrid(); return; }',
            1,
        )
        text = text.replace(
            'if(t.id==="q"&&$("#grid")){ F.q=t.value.trim(); renderGrid(); }',
            'if(t.id==="q"&&$("#grid")){ shown=24; F.q=t.value.trim(); renderGrid(); }',
            1,
        )
        text = text.replace(
            'document.addEventListener("input",e=>{ const t=e.target; if(t.id==="q"&&$("#grid")){ shown=24; F.q=t.value.trim(); renderGrid(); } else if(t.dataset.in){ vals[t.dataset.in]=t.value; renderPrompt(); } });',
            'document.addEventListener("input",e=>{ const t=e.target; if(t.id==="q"&&$("#grid")){ shown=24; F.q=t.value.trim(); renderGrid(); } else if(t.dataset.in){ vals[t.dataset.in]=t.value; renderPrompt(); } });\n'
            'document.addEventListener("change",e=>{ if(e.target.id==="kaiSub"){ F.sub=e.target.value; shown=24; renderGrid(); } });',
            1,
        )
        old_boot = 'F.q=new URLSearchParams(location.search).get("q")||""; $("#q").value=F.q; renderCats();renderGrid();'
        new_boot = 'const _p=new URLSearchParams(location.search); F.q=_p.get("q")||""; F.cat=_p.get("bucket")||"all"; F.sub=_p.get("sub")||""; if(!BUCKETS.some(b=>b[0]===F.cat)) F.cat="all"; $("#q").value=F.q; renderCats();renderGrid();'
        if old_boot not in text:
            raise SystemExit("explore boot line not found")
        text = text.replace(old_boot, new_boot, 1)
    if 'id="kaiSub"' not in text:
        text = text.replace(
            'id="cats" class="cats"></div></div></div>',
            'id="cats" class="cats"></div></div><div class="wrap kai-sub"><label for="kaiSub">Subcategory</label><select id="kaiSub"><option value="">All subcategories</option></select></div></div>',
            1,
        )
        text = text.replace('id="grid" class="grid"></div>', 'id="grid" class="grid"></div><div id="more" class="morewrap"></div>', 1)
    if "kai-catalog.js" not in text:
        text = text.replace("<script>\n(function(){", '<script src="data/kai-catalog.js"></script><script>\n(function(){', 1)
    extra = ".cats{justify-content:flex-start!important}.kai-sub{display:flex;align-items:center;gap:12px;padding:4px 0 14px;flex-wrap:wrap}.kai-sub select{height:42px;border-radius:999px;border:1px solid #d5ddd4;padding:0 14px;max-width:100%;background:#fff}.morewrap{display:flex;justify-content:center;padding:8px 0 48px}.morewrap .btn{height:48px;padding:0 22px;border-radius:999px;background:#173b29;color:#fff;font-weight:700}a.card{color:inherit}"
    if "kai-sub" not in text.split("id=\"polish\"")[-1][:2500]:
        text = text.replace(
            "@media(max-width:760px){main.wrap.sect{padding:28px 20px 48px!important}.brand{font-size:var(--fs-title-3)}}\n</style>",
            "@media(max-width:760px){main.wrap.sect{padding:28px 20px 48px!important}.brand{font-size:var(--fs-title-3)}}\n" + extra + "\n</style>",
            1,
        )
    path.write_text(text, encoding="utf-8")


def update_llms(prompts):
    lines = []
    for item in prompts:
        lines.append("- [" + item["title"].replace("]", "") + "](https://kunalai.in/kai/" + item["id"] + ".html): " + item["subcategory"])
    block = "<!-- KAI-LIST -->\n" + "\n".join(lines) + "\n<!-- /KAI-LIST -->"
    # The long prompt lists live in data/llms-full.md (published as llms-full.txt). llms.txt stays short.
    path = ROOT / "data" / "llms-full.md"
    text = path.read_text(encoding="utf-8")
    if "<!-- KAI-LIST -->" in text:
        text = re.sub(r"<!-- KAI-LIST -->.*?<!-- /KAI-LIST -->", block, text, count=1, flags=re.S)
    else:
        text = text.replace("<!-- /PROMPT-LIST -->", "<!-- /PROMPT-LIST -->\n" + block, 1)
    path.write_text(text, encoding="utf-8")
    summary = (
        "\n\n## The 1,000-prompt bank\n"
        "One thousand more prompts live at https://kunalai.in/kai/KAI-0001.html through https://kunalai.in/kai/KAI-1000.html. "
        "They are grouped into 12 buckets. The full list is directly above. The original 100 hand-built prompts stay at prompt-*.html.\n"
    )
    for md_name in ("data/llms-full.md", "llms-full.txt"):
        md_path = ROOT / md_name
        if not md_path.exists():
            continue
        md = md_path.read_text(encoding="utf-8")
        if "## The 1,000-prompt bank" not in md:
            if "<!-- /PROMPT-LIST -->" in md:
                md = md.replace("<!-- /PROMPT-LIST -->", "<!-- /PROMPT-LIST -->" + summary, 1)
            else:
                md += summary
            md_path.write_text(md, encoding="utf-8")


def update_sitemap():
    path = ROOT / "sitemap.xml"
    text = path.read_text(encoding="utf-8")
    extra = []
    for name, _slug, num, _short in BUCKETS:
        loc = "https://kunalai.in/collection-" + str(num) + ".html"
        if "<loc>" + loc + "</loc>" not in text:
            extra.append("<url><loc>" + loc + "</loc><lastmod>2026-11-28</lastmod></url>")
    for i in range(1, 1001):
        loc = "https://kunalai.in/kai/KAI-" + f"{i:04d}" + ".html"
        if "<loc>" + loc + "</loc>" not in text:
            extra.append("<url><loc>" + loc + "</loc><lastmod>2026-11-28</lastmod></url>")
    if extra:
        text = text.replace("</urlset>", "".join(extra) + "</urlset>")
        path.write_text(text, encoding="utf-8")
    return len(extra)


def main():
    prompts = json.loads(DATA.read_text(encoding="utf-8"))
    if len(prompts) != 1000:
        raise SystemExit("expected 1000 prompts")
    ids = [p["id"] for p in prompts]
    if ids != ["KAI-" + f"{i:04d}" for i in range(1, 1001)]:
        raise SystemExit("prompt ids are not KAI-0001 through KAI-1000")
    scan(prompts)
    subs = []
    for item in prompts:
        if item["subcategory"] not in subs:
            subs.append(item["subcategory"])
    if len(subs) != 100:
        raise SystemExit("expected 100 subcategories, found " + str(len(subs)))
    make_images(subs)
    write_pages(prompts)
    write_catalog(prompts)
    hands = hand_cards()
    write_collections(prompts, hands)
    patch_explore()
    update_llms(prompts)
    added = update_sitemap()
    counts = defaultdict(int)
    guard_n = defaultdict(int)
    for item in prompts:
        counts[item["bucket"]] += 1
        for guard in guards_for(item):
            guard_n[guard.split(".")[0]] += 1
    print("kai prompts", len(prompts), "subcategories", len(subs))
    for name, n in counts.items():
        print(f"  {n:4} {name}")
    print("guards", dict(guard_n))
    print("sitemap urls added", added)


if __name__ == "__main__":
    main()
