#!/usr/bin/env python3
"""Builds the living homepage (index.html).

  python scripts/build_home.py

Keeps the JSON-LD blocks already in index.html, then rewrites the rest of the page.
Afterwards run python scripts/build_built.py to fill the Featured tools strip and the newsletter block.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import kr_shell  # noqa: E402

_CUR = (ROOT / "index.html").read_text(encoding="utf-8")
LD = "\n".join(re.findall(r'<script type="application/ld\+json">[\s\S]*?</script>', _CUR))
if not LD:
    raise SystemExit("index.html must keep its JSON-LD")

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
            % (z[0], i, n, z[0], z[1], z[2], "true" if i == 5 else "false", n, t, n)
        )
    return "".join(out)


QUICK = [
    ("A gift that money can't buy", "/prompt-gift.html"),
    ("Board exam revision plan", "/prompt-board-exams.html"),
    ("A hard email, said kindly", "/prompt-hard-email.html"),
    ("Ask for a raise", "/prompt-salary.html"),
    ("This week's tiffin plan", "/prompt-tiffin.html"),
    ("A weekend with the kids", "/prompt-weekend.html"),
]

CSS = r"""
<style>
.kh{color:var(--kr-ink);font-family:var(--kr-sans)}
.kh *{box-sizing:border-box}
.kh-w{max-width:1180px;margin:0 auto;padding:0 24px}
html[data-kr="home"] body{margin:0}
.kh-hero{position:relative;display:block;max-width:1280px;padding:28px 24px 24px;min-height:0}
.kh-hero canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:0}
.kh-hero>*{position:relative;z-index:1;min-width:0}
.kh-hero-main{display:flex;flex-direction:column;justify-content:flex-start;min-height:0}
.kh-hero-foot{display:grid;grid-template-columns:minmax(0,1fr) minmax(220px,320px);gap:36px;align-items:end;margin-top:28px}
.kh-who{display:flex;align-items:center;gap:12px;margin:0 0 18px;font-size:15px;color:var(--kr-muted)}
.kh-who img{display:none;width:44px;height:44px;border-radius:50%;object-fit:cover}
.kh-who b{color:var(--kr-ink)}
.kh h1{font-family:var(--kr-display);font-weight:800;font-size:clamp(40px,4.8vw,64px);line-height:.96;letter-spacing:-.04em;margin:0 0 8px;max-width:none}
.kh-linebit{display:block;white-space:nowrap}
.kh-lede{font-size:clamp(18px,1.5vw,21px);line-height:1.45;color:var(--kr-muted);max-width:28em;margin:0 0 24px}
.kh-cta{display:flex;flex-wrap:wrap;gap:12px}
.kh-btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 22px;border-radius:999px;font:700 16px/1.2 var(--kr-sans);text-decoration:none;border:1.5px solid var(--kr-ink)}
.kh-btn.p{background:var(--kr-ink);color:#fff}
.kh-btn.s{background:transparent;color:var(--kr-ink)}
.kh-btn:focus-visible,.kh-task:focus-visible,.kh-q input:focus-visible,.kh-chip:focus-visible{outline:3px solid var(--kr-rose);outline-offset:3px}
.kh-note{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;font-size:15px;color:var(--kr-muted);margin:16px 0 0}
.kh-note a{color:var(--kr-ink);font-weight:700}
.kh-note span{white-space:nowrap}
.kh-portrait{margin:0;justify-self:end;width:min(100%,320px)}
.kh-portrait img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:28px 28px 8px 28px;background:#d9ddd8}
.kh-line{background:var(--kr-ink);color:#F4F6F3;margin:28px 0 0;padding:64px 0}
html[data-kr] .kh .kh-line h2{color:#fff!important;font-family:var(--kr-display);font-weight:800;font-size:clamp(32px,4.4vw,56px);line-height:1.02;letter-spacing:-.04em;margin:0 0 10px;max-width:14ch}
html[data-kr] .kh .kh-line p.kh-sub{font-size:17px;line-height:1.5;color:#C9D1CB;max-width:36em;margin:0 0 28px}
html[data-kr] .kh .kh-line p.kh-sub a{color:#fff}
.kh-axis{position:relative;height:56px;margin:0 8px 10px}
.kh-zones{position:absolute;inset:22px 0 auto 0;height:10px;display:grid;grid-template-columns:3.5fr 3fr 3.5fr;border-radius:99px;overflow:hidden}
.kh-pt{position:absolute;top:23px;left:calc(var(--x)*10%);width:10px;height:10px;margin-left:-5px;border-radius:50%;background:var(--kr-ink);opacity:.55}
.kh-zones i{display:block}
.kh-zones i:nth-child(1){background:#7FA88F}.kh-zones i:nth-child(2){background:#E75262}.kh-zones i:nth-child(3){background:#F4F6F3}
.kh-mark{position:absolute;top:8px;left:calc(var(--x,6)*10%);width:4px;height:40px;margin-left:-2px;background:#fff;border-radius:2px;box-shadow:0 0 0 3px var(--kr-ink);transition:left .45s cubic-bezier(.2,.8,.2,1)}
.kh-ticks{position:relative;height:22px;margin:0 8px 8px;font-size:14px;color:#AFC2B6}
.kh-ticks span{position:absolute;left:calc(var(--x)*10%);transform:translateX(-50%)}
.kh-zl{display:grid;grid-template-columns:3.5fr 3fr 3.5fr;margin:4px 8px 28px;font-size:15px;font-weight:700;color:#E6ECE7;text-align:center}
.kh-board{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px;align-items:start}
.kh-tasks{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.kh-task{width:100%;display:flex;align-items:center;gap:12px;min-height:48px;padding:10px 14px;border-radius:14px;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.04);color:#F4F6F3;font:400 16px/1.35 var(--kr-sans);text-align:left;cursor:pointer}
.kh-task:hover{background:rgba(255,255,255,.09)}
.kh-task[aria-pressed="true"]{background:#F4F6F3;color:var(--kr-ink);border-color:#F4F6F3}
.kh-dot{flex:none;width:12px;height:12px;border-radius:50%}
.kh-off .kh-dot{background:#7FA88F}.kh-team .kh-dot{background:#E75262}.kh-hold .kh-dot{background:#fff;box-shadow:inset 0 0 0 2px #7FA88F}
.kh-tname{flex:1}
.kh-tscore{font-family:var(--kr-display);font-weight:800;font-size:20px;min-width:1.5ch;text-align:right}
.kh-out{background:#F4F6F3;color:var(--kr-ink);border-radius:22px;padding:28px}
html[data-kr] .kh .kh-out .kh-oz{color:var(--kr-ink);font-family:var(--kr-display);font-weight:800;font-size:clamp(28px,3.4vw,40px);line-height:1.05;margin:0 0 6px}
.kh-out .kh-ot{font-size:16px;color:var(--kr-muted);margin:0 0 14px}
html[data-kr] .kh .kh-out .kh-od{color:var(--kr-ink);font-size:18px;line-height:1.5;margin:0 0 16px}
.kh-out .kh-rule{font-size:15px;line-height:1.5;color:var(--kr-muted);border-top:1px solid #D5DBD6;padding-top:14px;margin:0 0 18px}
.kh-prompts{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:36px;align-items:start;padding:64px 0 24px}
.kh h2.kh-h{font-family:var(--kr-display);font-weight:800;font-size:clamp(30px,3.6vw,46px);line-height:1.05;letter-spacing:-.04em;margin:0 0 10px}
.kh-p{font-size:17px;line-height:1.5;color:var(--kr-muted);margin:0 0 16px;max-width:28em}
.kh-q{display:flex;gap:8px;margin:0 0 16px}
.kh-q input{flex:1;min-width:0;min-height:52px;padding:0 16px;border:1.5px solid var(--kr-border);border-radius:999px;background:#fff;font:400 17px var(--kr-sans);color:var(--kr-ink)}
.kh-q button{min-height:52px;padding:0 20px;border:0;border-radius:999px;background:var(--kr-ink);color:#fff;font:700 16px var(--kr-sans);cursor:pointer}
.kh-chips{display:flex;flex-wrap:wrap;gap:10px;list-style:none;margin:0;padding:0}
.kh-chip{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;background:#fff;border:1px solid var(--kr-border);color:var(--kr-ink);text-decoration:none;font-size:16px}
.kh-chip:hover{border-color:var(--kr-ink)}
.kh-more{margin:18px 0 0;font-size:16px}
.kh-more a{color:var(--kr-ink);font-weight:700}
@media (max-width:860px){
 .kh-hero{padding:22px 24px 20px;min-height:0}
 .kh-hero-main{min-height:0;justify-content:flex-start}
 .kh-hero-foot{grid-template-columns:1fr;gap:18px}
 .kh-portrait{display:none}
 .kh-who img{display:block}
 .kh h1{font-size:clamp(28px,7.6vw,34px);max-width:none}
 .kh-linebit{white-space:normal}
 .kh-keep{display:block}
 .kh-cta .kh-btn{flex:1 1 100%}
 .kh-board,.kh-prompts{grid-template-columns:1fr;gap:20px}
 .kh-line{padding:40px 0}
 .kh-prompts{padding-top:40px}
}
@media (prefers-reduced-motion:reduce){.kh-mark{transition:none}.kh-hero canvas{display:none}}
html.kai-paused .kh-hero canvas{display:none}
</style>
"""

JS = r"""
<script>
(function(){var b=document.querySelectorAll('.kh-task'),m=document.querySelector('.kh-mark'),o=document.getElementById('kh-out');if(!b.length||!o)return;
function pick(el){b.forEach(function(x){x.setAttribute('aria-pressed',x===el?'true':'false')});var n=+el.dataset.n;m.style.setProperty('--x',n);
o.querySelector('.kh-oz').textContent=el.dataset.zl;o.querySelector('.kh-ot').textContent=el.querySelector('.kh-tname').textContent+': '+n+' out of 10';o.querySelector('.kh-od').textContent=el.dataset.zd;
if(window.track)try{track('home_line_pick',{item:el.dataset.i})}catch(e){}}
b.forEach(function(x){x.addEventListener('click',function(){pick(x)})});
})();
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
        + LD + CSS + "</head>"
    )
    head = kr_shell.head_inject(head + "<body></body></html>", "home")
    head = head[: head.index("</head>") + 7]
    body = (
        "<body>\n" + kr_shell.header_html("") +
        '<main class="kh" id="main">'
        '<section class="kh-w kh-hero" aria-labelledby="kh-h1">'
        '<canvas id="kh-line-canvas" aria-hidden="true"></canvas>'
        '<div class="kh-hero-main"><p class="kh-who"><img src="/assets/kunal-mukherjee.jpg" alt="" width="44" height="44">'
        "<span><b>Kunal Mukherjee</b> · Mumbai</span></p>"
        '<h1 id="kh-h1"><span class="kh-linebit">Don\'t learn AI.</span>'
        '<span class="kh-linebit">Get better at <span class="kh-keep">everything</span></span>'
        '<span class="kh-linebit">you care&nbsp;about.</span></h1>'
        '<div class="kh-hero-foot"><div>'
        '<p class="kh-lede">Free tools and prompts for work and family. No sign-up.</p>'
        '<div class="kh-cta"><a class="kh-btn p" href="/explore.html" data-kr-ev="home_cta" data-item="prompts">Find a prompt</a>'
        '<a class="kh-btn s" href="#kr-tools-h" data-kr-ev="home_cta" data-item="tools">Try a free tool</a></div>'
        '<p class="kh-note"><a href="/about/">About Kunal</a><span>20+ years</span><span>Disney, UTV, Zoom&nbsp;TV</span></p>'
        '</div><figure class="kh-portrait"><img src="/assets/kunal-mukherjee.jpg" alt="Kunal Mukherjee" width="400" height="500" fetchpriority="high"></figure>'
        "</div></div></section>"
        "<!--KR-TOOLS--><!--/KR-TOOLS-->"
        '<section class="kh-line" aria-labelledby="kh-line-h" data-reveal><div class="kh-w">'
        '<h2 id="kh-line-h">Where should AI stop?</h2>'
        '<p class="kh-sub">Pick a task. <a href="/human-line/">The Human Line by Kunal Mukherjee</a> scores it, then names the zone.</p>'
        '<div class="kh-axis" aria-hidden="true"><div class="kh-zones"><i></i><i></i><i></i></div>'
        + "".join('<span class="kh-pt" style="--x:%d"></span>' % n for _, n in TASKS)
        + '<span class="kh-mark" style="--x:%d"></span></div>' % t5[1]
        + '<div class="kh-ticks" aria-hidden="true"><span style="--x:0">0</span><span style="--x:2">2</span><span style="--x:4">4</span><span style="--x:6">6</span><span style="--x:8">8</span><span style="--x:10">10</span></div>'
        '<div class="kh-zl" aria-hidden="true"><span>Hand it off</span><span>Team up</span><span>Hold it yourself</span></div>'
        '<div class="kh-board"><ul class="kh-tasks" aria-label="Eight tasks, scored">'
        + task_buttons()
        + "</ul>"
        '<div class="kh-out" id="kh-out" aria-live="polite"><p class="kh-oz">%s</p><p class="kh-ot">%s: %d out of 10</p><p class="kh-od">%s</p>'
        '<p class="kh-rule">Spend, hiring, pricing, legal and public statements always need a named human.</p>'
        '<a class="kh-btn p" href="/check/" data-kr-ev="home_cta" data-item="check">Take the 3-minute check</a></div></div>'
        "</div></section>" % (z5[1], t5[0], t5[1], z5[2])
        + "<!--KR-NEWS--><!--/KR-NEWS-->"
        '<section class="kh-w kh-prompts" aria-labelledby="kh-p-h" data-reveal><div>'
        '<h2 class="kh-h" id="kh-p-h">Need a prompt?</h2>'
        '<p class="kh-p">Pick one, fill in your details, copy it into ChatGPT or Claude.</p></div>'
        '<div><form class="kh-q" action="/explore.html" role="search" id="kh-qf"><input name="q" aria-label="Find a prompt" placeholder="Try: birthday, salary, tiffin">'
        '<button type="submit">Find</button></form>'
        '<ul class="kh-chips" aria-label="Popular prompts">' + chips + "</ul>"
        '<p class="kh-more"><a href="/prompt-packs/">Browse Prompt Packs</a></p></div></section>'
        "</main>\n" + kr_shell.footer_html("index.html") + JS + "\n</body>\n</html>\n"
    )
    return head + "\n" + body


(ROOT / "index.html").write_text(page(), encoding="utf-8")
print("wrote index.html")
