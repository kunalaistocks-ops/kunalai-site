#!/usr/bin/env python3
"""Builds the person-led homepage (index.html), December 2026.

  python scripts/build_home.py

Keeps the JSON-LD blocks already in index.html (edit them there), then rewrites
the rest of the page. The FAQ stays in JSON-LD only, so the visible page stays short.
Afterwards run python scripts/build_built.py to fill the Featured tools strip
and the newsletter block.
"""
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import kr_shell  # noqa

_CUR = (ROOT / "index.html").read_text(encoding="utf-8")
LD = "\n".join(re.findall(r'<script type="application/ld\+json">[\s\S]*?</script>', _CUR))
if not LD:
    raise SystemExit("index.html must keep its JSON-LD")
LD = LD.replace('"dateModified":"2026-12-18"', '"dateModified":"2026-12-22"')

# The eight worked examples published on /human-line/ (score, zone). Do not invent new ones here.
TASKS = [
    ("Notes from an internal meeting", 0),
    ("Resizing and reformatting campaign assets", 1),
    ("First-pass competitor research", 2),
    ("Notes from a board or leadership meeting", 4),
    ("A campaign concept for a launch", 6),
    ("Writing the campaign brief", 6),
    ("Replying to an upset key client", 7),
    ("Writing performance reviews", 9),
]

def zone(n):
    if n <= 3:
        return ("off", "Hand it off", "AI drafts and does the task. A person spot-checks.")
    if n <= 6:
        return ("team", "Team up with AI", "AI drafts. A person challenges, edits and approves.")
    return ("hold", "Hold it yourself", "AI may inform. A person decides.")

def task_buttons():
    out = []
    for i, (t, n) in enumerate(TASKS):
        z = zone(n)
        out.append(
            '<li><button type="button" class="kh-task kh-%s" data-i="%d" data-n="%d" data-z="%s" data-zl="%s" data-zd="%s" '
            'aria-pressed="%s" style="--x:%d"><span class="kh-dot" aria-hidden="true"></span>'
            '<span class="kh-tname">%s</span><span class="kh-tscore">%d</span></button></li>'
            % (z[0], i, n, z[0], z[1], z[2], "true" if i == 5 else "false", n, t, n))
    return "".join(out)

QUICK = [("A gift that money can't buy", "/prompt-gift.html"),
         ("Board exam revision plan", "/prompt-board-exams.html"),
         ("A hard email, said kindly", "/prompt-hard-email.html"),
         ("Ask for a raise", "/prompt-salary.html"),
         ("This week's tiffin plan", "/prompt-tiffin.html"),
         ("A weekend with the kids", "/prompt-weekend.html")]

CSS = r"""
<style>
.kh{--paper:#F8F6F0;--ink:#1F2622;--muted:#4F5A52;--forest:#285B46;--deep:#173B29;--marigold:#F2B33D;--sage:#DDE8DF;--line:#E4E5DE;color:var(--ink);font-family:var(--kr-sans)}
.kh *{box-sizing:border-box}
.kh-w{max-width:1200px;margin:0 auto;padding:0 24px}
html[data-kr="home"] body{margin:0}
.kh-hero{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,4fr);gap:48px;align-items:center;padding-top:56px;padding-bottom:40px}
.kh-who{display:flex;align-items:center;gap:12px;margin:0 0 18px;font-size:15px;color:var(--muted)}
.kh-who img{display:none;width:44px;height:44px;border-radius:50%;object-fit:cover}
.kh-who b{color:var(--ink)}
.kh h1{font-family:var(--kr-display);font-weight:500;font-size:clamp(40px,6.2vw,76px);line-height:1.02;letter-spacing:-.025em;margin:0 0 18px;max-width:12ch;text-wrap:balance}
.kh-lede{font-size:clamp(18px,1.5vw,20px);line-height:1.5;color:var(--muted);max-width:28em;margin:0 0 26px}
.kh-lede b{color:var(--ink);font-weight:700}
.kh-cta{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.kh-btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 24px;border-radius:12px;font:700 17px/1.2 var(--kr-sans);text-decoration:none;border:2px solid var(--forest);transition:background .15s,color .15s,transform .15s}
.kh-btn.p{background:var(--forest);color:#fff}
.kh-btn.p:hover{background:var(--deep);border-color:var(--deep)}
.kh-btn.s{background:transparent;color:var(--forest)}
.kh-btn.s:hover{background:var(--sage)}
.kh-btn:focus-visible,.kh-task:focus-visible,.kh-q input:focus-visible,.kh-chip:focus-visible{outline:3px solid var(--marigold);outline-offset:3px}
.kh-note{font-size:15px;color:var(--muted);margin:14px 0 0}
.kh-portrait{margin:0;justify-self:end;width:100%;max-width:320px}
.kh-portrait img{display:block;width:100%;aspect-ratio:1;object-fit:cover;border-radius:24px;background:var(--sage);box-shadow:0 18px 40px -24px rgba(23,59,41,.45)}
.kh-proof{border-top:1px solid var(--line);padding:16px 0 4px;margin:0}
.kh-proof p{margin:0;font-size:15px;color:var(--muted)}
.kh-proof b{color:var(--ink);font-weight:700}
/* The Human Line band */
.kh-line{background:var(--deep);color:#F3F1EA;margin:48px 0;padding:64px 0}
html[data-kr] .kh .kh-line h2{color:#fff!important;font-family:var(--kr-display);font-weight:500;font-size:clamp(32px,4.2vw,52px);line-height:1.1;margin:0 0 12px;max-width:16ch;color:#fff}
.kh-line .kh-sub{font-size:17px;line-height:1.5;color:#CFD9D2;max-width:36em;margin:0 0 32px}
.kh-line .kh-sub a{color:#fff}
.kh-axis{position:relative;height:56px;margin:0 8px 10px}
.kh-zones{position:absolute;inset:22px 0 auto 0;height:12px;display:grid;grid-template-columns:3.5fr 3fr 3.5fr;border-radius:6px;overflow:hidden}
.kh-pt{position:absolute;top:23px;left:calc(var(--x)*10%);width:10px;height:10px;margin-left:-5px;border-radius:50%;background:var(--deep);opacity:.55}
.kh-zones i{display:block}
.kh-zones i:nth-child(1){background:#7FA88F}.kh-zones i:nth-child(2){background:var(--marigold)}.kh-zones i:nth-child(3){background:#F3F1EA}
.kh-mark{position:absolute;top:8px;left:calc(var(--x,6)*10%);width:4px;height:40px;margin-left:-2px;background:#fff;border-radius:2px;box-shadow:0 0 0 3px var(--deep);transition:left .45s cubic-bezier(.2,.8,.2,1)}
.kh-ticks{position:relative;height:22px;margin:0 8px 8px;font-size:14px;color:#AFC2B6}
.kh-ticks span{position:absolute;left:calc(var(--x)*10%);transform:translateX(-50%)}
.kh-zl{display:grid;grid-template-columns:3.5fr 3fr 3.5fr;margin:4px 8px 32px;font-size:15px;font-weight:700;color:#E6ECE7;text-align:center}
.kh-board{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:32px;align-items:start}
.kh-tasks{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.kh-task{width:100%;display:flex;align-items:center;gap:12px;min-height:48px;padding:10px 14px;border-radius:12px;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.04);color:#F3F1EA;font:400 16px/1.35 var(--kr-sans);text-align:left;cursor:pointer}
.kh-task:hover{background:rgba(255,255,255,.09)}
.kh-task[aria-pressed="true"]{background:#F3F1EA;color:var(--deep);border-color:#F3F1EA}
.kh-dot{flex:none;width:12px;height:12px;border-radius:50%}
.kh-off .kh-dot{background:#7FA88F}.kh-team .kh-dot{background:var(--marigold)}.kh-hold .kh-dot{background:#fff;box-shadow:inset 0 0 0 2px #7FA88F}
.kh-tname{flex:1}
.kh-tscore{font-family:var(--kr-display);font-size:20px;min-width:1.5ch;text-align:right}
.kh-out{background:#F3F1EA;color:var(--ink);border-radius:18px;padding:28px}
html[data-kr] .kh .kh-out .kh-oz{color:var(--deep);font-family:var(--kr-display);font-size:clamp(30px,3.4vw,42px);line-height:1.1;margin:0 0 6px}
.kh-out .kh-ot{font-size:17px;color:var(--muted);margin:0 0 16px}
html[data-kr] .kh .kh-out .kh-od{color:var(--ink);font-size:18px;line-height:1.6;margin:0 0 18px}
.kh-out .kh-rule{font-size:15px;line-height:1.55;color:var(--muted);border-top:1px solid #D9D6CB;padding-top:14px;margin:0 0 20px}
.kh-out .kh-btn{min-height:48px}
/* Prompts */
.kh-prompts{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:40px;align-items:start;padding-top:56px;padding-bottom:16px}
.kh h2.kh-h{font-family:var(--kr-display);font-weight:500;font-size:clamp(30px,3.6vw,44px);line-height:1.12;margin:0 0 10px}
.kh-p{font-size:17px;line-height:1.5;color:var(--muted);margin:0 0 16px;max-width:28em}
.kh-q{display:flex;gap:8px;margin:0 0 18px}
.kh-q input{flex:1;min-width:0;min-height:52px;padding:0 16px;border:2px solid #CFC8B0;border-radius:12px;background:#fff;font:400 17px var(--kr-sans);color:var(--ink)}
.kh-q button{min-height:52px;padding:0 20px;border:0;border-radius:12px;background:var(--forest);color:#fff;font:700 16px var(--kr-sans);cursor:pointer}
.kh-chips{display:flex;flex-wrap:wrap;gap:10px;list-style:none;margin:0;padding:0}
.kh-chip{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;background:#fff;border:1px solid var(--line);color:var(--ink);text-decoration:none;font-size:16px}
.kh-chip:hover{border-color:var(--forest);color:var(--forest)}
.kh-more{margin:20px 0 0;font-size:16px}
.kh-more a{color:var(--forest);font-weight:700}
@media (max-width:860px){
 .kh-hero{grid-template-columns:1fr;gap:0;padding-top:24px;padding-bottom:24px}
 .kh-out .kh-btn{width:100%;text-align:center}
 .kh-portrait{display:none}
 .kh-who img{display:block}
 .kh h1{font-size:clamp(32px,8.2vw,42px);margin-bottom:14px;max-width:none}
 .kh-cta .kh-btn{flex:1 1 100%}
 .kh-board,.kh-prompts{grid-template-columns:1fr;gap:20px}
 .kh-line{padding:40px 0;margin:28px 0}
 .kh-pt{width:8px;height:8px;margin-left:-4px;top:24px}
 .kh-prompts{padding-top:36px}
}
@media (prefers-reduced-motion:no-preference){
 .kh-hero>div,.kh-portrait{animation:kh-rise .55s ease both}
 .kh-portrait{animation-delay:.08s}
 .kh-btn.p:hover{transform:translateY(-1px)}
}
@keyframes kh-rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.kh-mark,.kh-btn{transition:none}.kh-hero>div,.kh-portrait{animation:none}}
</style>
"""

JS = r"""
<script>
(function(){var b=document.querySelectorAll('.kh-task'),m=document.querySelector('.kh-mark'),o=document.getElementById('kh-out');if(!b.length||!o)return;
function pick(el){b.forEach(function(x){x.setAttribute('aria-pressed',x===el?'true':'false')});var n=+el.dataset.n;m.style.setProperty('--x',n);
o.querySelector('.kh-oz').textContent=el.dataset.zl;o.querySelector('.kh-ot').textContent=el.querySelector('.kh-tname').textContent+': '+n+' out of 10';o.querySelector('.kh-od').textContent=el.dataset.zd;
if(window.track)try{track('home_line_pick',{item:el.dataset.i})}catch(e){}}
b.forEach(function(x){x.addEventListener('click',function(){pick(x)})});
var q=document.getElementById('kh-qf');})();
</script>
"""

def page():
    t5 = TASKS[5]
    z5 = zone(t5[1])
    chips = "".join('<li><a class="kh-chip" href="%s" data-kr-ev="home_prompt_chip">%s</a></li>' % (h, l) for l, h in QUICK)
    head = (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"/><meta content="width=device-width, initial-scale=1" name="viewport"/>'
        '<title>Kunal Mukherjee, Human + AI Strategist and Business Builder | kunalai.in</title>'
        '<link rel="canonical" href="https://kunalai.in/"/><link rel="icon" href="/favicon.svg" type="image/svg+xml"/>'
        '<link rel="icon" href="/favicon.ico" sizes="32x32"/><link rel="apple-touch-icon" href="/apple-touch-icon.png"/>'
        '<link rel="alternate" type="application/rss+xml" title="What the AI!?" href="/feed.xml"/>'
        '<meta content="Kunal Mukherjee, Human + AI strategist in Mumbai. Free AI tools for work and family, The Human Line by Kunal Mukherjee, and the weekly newsletter What the AI!?." name="description"/>'
        '<meta content="Kunal Mukherjee, Human + AI Strategist and Business Builder | kunalai.in" property="og:title"/>'
        '<meta content="Free tools and prompts for work and family, by Kunal Mukherjee. Made in Mumbai." property="og:description"/>'
        '<meta content="website" property="og:type"/><meta content="https://kunalai.in/" property="og:url"/>'
        '<meta content="summary_large_image" name="twitter:card"/>'
        '<meta content="Kunal Mukherjee, Human + AI Strategist and Business Builder | kunalai.in" name="twitter:title"/>'
        '<meta content="Free tools and prompts for work and family, by Kunal Mukherjee. Made in Mumbai." name="twitter:description"/>'
        '<meta content="https://kunalai.in/og-image.png" property="og:image"/><meta content="1200" property="og:image:width"/>'
        '<meta content="630" property="og:image:height"/><meta content="Kunal Mukherjee, Human + AI strategist and business builder. kunalai.in" property="og:image:alt"/>'
        '<meta content="https://kunalai.in/og-image.png" name="twitter:image"/>'
        '<link rel="preload" as="image" href="/assets/kunal-mukherjee.jpg">'
        + LD + CSS + '</head>'
    )
    head = kr_shell.head_inject(head + "<body></body></html>", "home")
    head = head[:head.index("</head>") + 7]
    body = (
        '<body>\n' + kr_shell.header_html("") +
        '<main class="kh" id="main">'
        '<section class="kh-w kh-hero" aria-labelledby="kh-h1">'
        '<div><p class="kh-who"><img src="/assets/kunal-mukherjee.jpg" alt="" width="44" height="44">'
        '<span><b>Kunal Mukherjee</b> · Mumbai</span></p>'
        '<h1 id="kh-h1">Don\'t learn AI. Get better at everything you care about.</h1>'
        '<p class="kh-lede">Free tools and prompts for work and family. No sign-up.</p>'
        '<div class="kh-cta"><a class="kh-btn p" href="/explore.html" data-kr-ev="home_cta" data-item="prompts">Find a prompt</a>'
        '<a class="kh-btn s" href="#kr-tools-h" data-kr-ev="home_cta" data-item="tools">Try a free tool</a></div>'
        '<p class="kh-note"><a href="/about/">About Kunal</a> · 20+ years · Disney, UTV, Zoom TV</p></div>'
        '<figure class="kh-portrait"><img src="/assets/kunal-mukherjee.jpg" alt="Kunal Mukherjee" width="400" height="400" fetchpriority="high"></figure>'
        '</section>'
        '<!--KR-TOOLS--><!--/KR-TOOLS-->'
        '<section class="kh-line" aria-labelledby="kh-line-h"><div class="kh-w">'
        '<h2 id="kh-line-h">Where should AI stop?</h2>'
        '<p class="kh-sub">Pick a task. <a href="/human-line/">The Human Line by Kunal Mukherjee</a> scores it, then names the zone.</p>'
        '<div class="kh-axis" aria-hidden="true"><div class="kh-zones"><i></i><i></i><i></i></div>' + "".join('<span class="kh-pt" style="--x:%d"></span>' % n for _, n in TASKS) + '<span class="kh-mark" style="--x:%d"></span></div>'
        '<div class="kh-ticks" aria-hidden="true"><span style="--x:0">0</span><span style="--x:2">2</span><span style="--x:4">4</span><span style="--x:6">6</span><span style="--x:8">8</span><span style="--x:10">10</span></div>'
        '<div class="kh-zl" aria-hidden="true"><span>Hand it off</span><span>Team up</span><span>Hold it yourself</span></div>'
        '<div class="kh-board"><ul class="kh-tasks" aria-label="Eight tasks, scored">' % t5[1] + task_buttons() + '</ul>'
        '<div class="kh-out" id="kh-out" aria-live="polite"><p class="kh-oz">%s</p><p class="kh-ot">%s: %d out of 10</p><p class="kh-od">%s</p>'
        '<p class="kh-rule">Spend, hiring, pricing, legal and public statements always need a named human.</p>'
        '<a class="kh-btn p" href="/check/" data-kr-ev="home_cta" data-item="check">Take the 3-minute check</a></div></div>'
        '</div></section>' % (z5[1], t5[0], t5[1], z5[2]) +
        '<!--KR-NEWS--><!--/KR-NEWS-->'
        '<section class="kh-w kh-prompts" aria-labelledby="kh-p-h"><div>'
        '<h2 class="kh-h" id="kh-p-h">Need a prompt?</h2>'
        '<p class="kh-p">Pick one, fill in your details, copy it into ChatGPT or Claude.</p></div>'
        '<div><form class="kh-q" action="/explore.html" role="search" id="kh-qf"><input name="q" aria-label="Find a prompt" placeholder="Try: birthday, salary, tiffin">'
        '<button type="submit">Find</button></form>'
        '<ul class="kh-chips" aria-label="Popular prompts">' + chips + '</ul>'
        '<p class="kh-more"><a href="/prompt-packs/">Browse Prompt Packs</a></p></div></section>'
        '</main>\n' + kr_shell.footer_html("index.html") + JS + '\n</body>\n</html>\n'
    )
    return head + "\n" + body

(ROOT / "index.html").write_text(page(), encoding="utf-8")
print("wrote index.html")
