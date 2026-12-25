"""Version 3.0: the front page built around five reader jobs, plus For you, Saved, Sign in, search and the shared page frame."""
import re,html,json
from briefs import B,PL,DO,VW
e=html.escape
IC=dict(find='<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/>',save='<path d="M6 3.5h12v17l-6-4.6-6 4.6z"/>',home='<path d="M3.5 5h17v14.5h-17zM3.5 9.5h17M12 13h5M12 16h5M7 13h2v3H7z"/>',you='<circle cx="12" cy="8" r="4"/><path d="M4 20.5c.8-4 4-6 8-6s7.200 2 8 6"/>',tools='<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.200"/><circle cx="9" cy="17" r="2.200"/>',menu='<path d="M4 7h16M4 12h16M4 17h16"/>',x='<path d="m5 5 14 14M19 5 5 19"/>')
ic=lambda n:f'<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">{IC[n]}</svg>'
save=lambda u,t:f'<button class="sv" data-save="{u}" aria-pressed="false" aria-label="Save: {e(re.sub("<.*?>","",t))}">{ic("save")}<span>Save</span></button>'
INT=(('all','All'),('careers','Careers'),('business','Business'),('money','Money'),('family','Family'))
chips=lambda lab:f'<div class="fil" role="group" aria-label="{lab}">'+''.join(f'<button data-int="{k}" aria-pressed="{str(k=="all").lower()}">{t}</button>' for k,t in INT)+'</div>'
def mic(id):
    b=lambda *v:'<i class="mb1">'+''.join(f'<s style="--v:{abs(a)}%"{" class=hi" if h else ""}></s>' for a,h in v)+'</i>'
    c=lambda *v:'<i class="mc1">'+''.join(f'<s style="--v:{a}%"{" class=hi" if h else ""}></s>' for a,h in v)+'</i>'
    return {'jobs':'<b>+11%</b>'+b((92,1),(66,0),(50,0),(4,0)),'memory':'<b>$586</b>'+c((46,0),(59,1),(69,0)),'shortlist':'<b>71%</b>'+b((71,1),(63,0)),'mulehunter':'<b>843K</b>'+b((72,0),(28,1)),'children':'<b>13 to 15</b>'+c((40,0),(70,1),(40,0)),'trainradar':'<b>12,411</b>'+b((100,0),(17,1))}[id]
def frame(P,NAV,cur,n,title,desc,body,js,E,FONT,x,ME,one=False):
    nav=''.join(f'<a href="{k}.html"{" aria-current=page" if cur(k) else ""}>{t}</a>' for k,t in NAV)
    bar=''.join(f'<a href="{u}.html" data-bar="{u}"{" aria-current=page" if n==u else ""}>{ic(i)}<span>{t}</span>{"<em data-n hidden></em>" if u=="saved" else ""}</a>' for u,i,t in(('index','home','Today'),('for-you','you','For you'),('tools','tools','Tools'),('saved','save','Saved')))
    head=f'''<a class="skip" href="#main">Skip to content</a>
<p class="note"><span class="w">Preview, not the live site.<span> Views signed by Kunal are drafts.</span></span></p>
<header class="mh"><div class="w"><a class="wm" href="index.html" aria-label="kunalai.in, home">kunalai<b>.</b>in</a><p class="m dt">{E["weekday"]}, {E["date"]}</p><button class="ib" data-open="find" aria-label="Search">{ic("find")}<span>Search</span></button><a class="si" href="signin.html">Sign in</a><a class="sb" href="newsletter.html#get">Subscribe</a></div></header>
<nav aria-label="Main"><div class="w ns">{nav}</div></nav>'''
    foot=f'''<footer><div class="w"><a class="wm" href="index.html">kunalai<b>.</b>in</a><div class="ln"><a href="about.html">About</a><a href="tools.html">Tools</a><a href="prompts.html">Prompts</a><a href="learn.html">Learn</a>{x(ME,'LinkedIn')}{x('https://www.instagram.com/whattheai2027/','Instagram')}{x('https://www.youtube.com/@whattheai2027','YouTube')}<a href="privacy.html">Privacy</a></div><p class="m">Every news story links to its source. Edited in Mumbai by Kunal Mukherjee.</p><p class="m">Preview v3.0, {E['date']}. For Kunal: <a href="approve.html">how you would approve each day</a>.</p></div></footer>
<div class="bar5">{bar}<button data-open="menu">{ic("menu")}<span>Menu</span></button></div>
<dialog id="find" aria-label="Search"><div class="dh"><label for="q" class="vh">Search stories, tools, prompts and guides</label><input id="q" type="search" placeholder="Search stories, tools and prompts" autocomplete="off" enterkeyhint="search"><button class="ib" data-close aria-label="Close search">{ic("x")}</button></div><div id="qr" aria-live="polite"></div></dialog>
<dialog id="menu" aria-label="Menu"><div class="dh"><b>Menu</b><button class="ib" data-close aria-label="Close menu">{ic("x")}</button></div><div class="ml2">{nav}<a href="for-you.html">For you</a><a href="saved.html">Saved</a></div><div class="bts"><a class="bt p" href="newsletter.html#get">Subscribe free</a><a class="bt" href="signin.html">Sign in</a></div></dialog>
<p id="toast" role="status"></p>'''
    meta=lambda css:f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="robots" content="noindex"><meta name="theme-color" content="#0F172A">
<title>{title} | kunalai.in</title><meta name="description" content="{e(desc)}">
{css}</head><body>'''
    if one:return meta,head,foot
    return meta(f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="{FONT}"><link rel="stylesheet" href="pro.css"><link rel="stylesheet" href="front.css">')+head+f'<main id="main">{body}</main>'+foot+js+'<script src="ix.js"></script><script src="pro.js"></script><script src="front.js"></script></body></html>'
def mins(s):return max(2,round(len(re.sub('<.*?>','',' '.join([s['deck'],*s['what'],*s['why'],*s['you'],*s['do'],*s['view']])).split())/220))
def add(P,E,S,ISS,T,EV,panel,by,news,x,ROLES,SUB,LI,day):
    st=E['stories'];u=lambda s:f'story-{s["id"]}.html'
    def item(i,s):
        h=EV[s['id']]
        return f'''<article class="nc{" ld" if i==0 else ""}" data-t="{" ".join(s["touches"])}" data-id="{u(s)}" data-o="{i}"><div class="fp"><div class="fpl">{panel(s)}</div><a class="fps" href="{u(s)}" tabindex="-1" aria-hidden="true"><span class="m">{h[0]}</span>{h[2](False)}</a></div><a class="mc" href="{u(s)}" tabindex="-1" aria-hidden="true">{mic(s["id"])}</a><div class="tx"><p class="k">{s["kicker"]}</p><h2><a href="{u(s)}">{s["head"]}</a></h2><p class="sl1">{s["line"]}</p><p class="sl1 lg">{s["deck"]}</p><p class="lv"><b>Why it matters.</b> {s["why"][0]}</p><div class="ft"><span class="m">{mins(s)} min read</span>{save(u(s),s["head"])}</div></div></article>'''
    def brief(i,b,hid=False):
        r=f'today.html#b-{b["id"]}'
        return f'''<details class="nb" id="b-{b["id"]}" data-t="{b["t"]}" data-id="{r}" data-o="{i}"><summary><span><span class="k">{b["k"]}, {b["pl"]}</span><b>{b["h"]}</b></span></summary><div class="bb"><p>{b["f"]}</p><p class="ch"><b>What it changes.</b> {b["c"]}</p><div class="ft"><span class="m">{x(b["u"],b["s"])}, {b["d"]}</span>{save(r,b["h"])}</div></div></details>'''
    N=len(st)+len(B)
    fr=f'''<div class="fh"><h1>Today’s briefing</h1><p class="m" id="cat" data-total="{N}">{N} stories</p></div>'''
    DOC=''.join(f'<div data-do="{d["t"]}"{"" if i==0 else " hidden"}><h3>{d["h"]}</h3><p class="m">Because of today’s story: <a href="{u(S[d["s"]])}">{S[d["s"]]["head"]}</a></p><p class="pq" id="do{i}">{d["p"]}</p><div class="bts"><button class="bt p" data-copy="#do{i}">Copy the prompt</button><button class="bt" data-nextdo>Show another</button></div></div>' for i,d in enumerate(DO))
    ROLE='<div class="role"><label for="role">Your role</label><select id="role"></select><p class="m" id="verdict" aria-live="polite" style="margin-top:10px"></p><dl class="rt"><div><dt>What AI is taking on</dt><dd id="absorb"></dd></div><div><dt>What stays with you</dt><dd id="stays"></dd></div><div><dt>The skill to build next</dt><dd id="skill"></dd></div></dl></div>'
    RJS='<script src="roles.js"></script>'
    views=''.join(f'<figure class="vq"><blockquote id="vq{i}">{q}</blockquote><figcaption><a href="{u(S[k])}">{S[k]["head"]}</a><button class="tb" data-copy="#vq{i}" data-by=" Kunal Mukherjee, kunalai.in">Copy this line</button></figcaption></figure>' for i,(k,q) in enumerate(VW))
    iss=lambda i:(f'<a href="issue-17.html">' if i['no']==17 else f'<a href="{i["url"]}" target="_blank" rel="noopener">')+f'<span>{i["no"]}</span><span><b>{i["title"]}</b><span class="m">{i["sum"]}</span><span class="m">{day(i["date"])}</span></span></a>'
    tops={}
    for k in [s['kicker'] for s in st]+[b['k'] for b in B]:tops[k]=tops.get(k,0)+1
    pls={}
    for p in list(PL.values())+[b['pl'] for b in B]:
        for q in (p.split(' and ')):q='United Kingdom' if q=='UK' else q;pls[q]=pls.get(q,0)+1
    tl=lambda d:''.join(f'<button data-q="{k}">{k}</button>' for k,v in sorted(d.items(),key=lambda a:(-a[1],a[0])))
    start=[('job-score.html','Score your job','Ten questions, two scores and a next step.','5 minutes'),('human-line.html','Decide what to hand to AI','Score any task with The Human Line by Kunal Mukherjee.','1 minute a task'),('course.html','Learn to prompt in 20 steps','From a first question to a template you reuse.','At your own pace'),('issue-17.html',ISS[0]['title'],f'The latest issue of What the AI!?, number {ISS[0]["no"]}.','Newsletter')]
    P['index']=("What AI changes for business, work and daily life","AI and technology news with clear analysis by Kunal Mukherjee: what happened, why it matters, how it affects you and what you can do.",f'''<section class="w front">{fr}{chips("Show stories about")}<a id="cont" hidden></a>
<div class="fg"><div class="ss" id="ss">{"".join(item(i,s) for i,s in enumerate(st))}<aside class="nc dc" data-t="" data-o="99"><div><p class="k">Do this today</p>{"".join(f'<h2 data-do="{d["t"]}"{"" if i==0 else " hidden"}><a href="#do">{d["h"]}</a></h2>' for i,d in enumerate(DO))}<a class="bt" href="#do">Get the prompt</a></div></aside></div>
<div class="bf"><h2 class="sh">In brief</h2><div id="bs" class="cut">{"".join(brief(i,b) for i,b in enumerate(B))}</div><button class="bt" id="mb">Show all {len(B)}</button></div></div></section>
<section class="sec w" id="fy"><div class="hd"><h2>What it means for you</h2><a href="for-you.html">Open your page</a></div><div class="two b"><div class="stack"><p class="deck">Choose your role once. This device remembers it.</p><p class="m">Ten roles, assessed by Kunal Mukherjee. An assessment, not a forecast.</p></div>{ROLE}</div></section>
<section class="sec w" id="view"><div class="hd"><h2>Kunal’s view, in one line each</h2><p class="m">Drafts, for Kunal’s edit</p></div><div class="vqs">{views}</div></section>
<section class="sec w" id="do"><div class="hd"><h2>One thing to do today</h2><a href="prompts.html">All prompts</a></div><div class="an dob">{DOC}</div></section>
<section class="sec w"><div class="hd"><h2>Start here</h2><a href="tools.html">All tools</a></div><div class="sts">{"".join(f'<article><h3><a href="{a}">{b}</a></h3><p>{c}</p><div class="ft"><span class="m">{d}</span>{save(a,b)}</div></article>' for a,b,c,d in start)}</div></section>
<section class="band"><div class="w s"><div class="stack"><h2>One email, every Saturday</h2><p>What the AI!? takes the week’s most important development and explains what it changes, in five minutes. Free, by Kunal Mukherjee.</p></div><div class="bts">{x(SUB,"Get it by email","bt p")}{x(LI,"Get it on LinkedIn","bt o")}</div></div></section>
<section class="sec w"><div class="hd"><h2>Past issues</h2><a href="newsletter.html">All {len(ISS)} issues</a></div><div class="is l">{"".join(iss(i) for i in ISS[1:5])}</div></section>
<section class="sec w tps"><div><div class="hd"><h2>By topic</h2></div><div class="tpl">{tl(tops)}</div></div><div><div class="hd"><h2>By place</h2></div><div class="tpl">{tl(pls)}</div></div></section>''',RJS)
    row=lambda i,s:item(i+1,s).replace('class="nc"','class="nc rw"')
    P['today']=("Today in AI","Every AI story for today, with what each one changes.",f'''<div class="w pg"><h1>Today in AI</h1><p class="deck">Everything for {E['date']}: six stories with analysis, and {len(B)} in brief.</p></div><section class="w front" style="padding-top:22px">{chips("Show stories about")}<div class="fg"><div class="ss al" id="ss">{"".join(row(i,s) for i,s in enumerate(st))}</div><div class="bf"><h2 class="sh">In brief</h2><div id="bs">{"".join(brief(i,b) for i,b in enumerate(B))}</div></div></div></section>
<section class="sec w"><div class="two"><div><div class="hd"><h2>A term worth knowing</h2></div><h3>{T['term']['term']}</h3><p style="margin-top:8px">{T['term']['def']}</p></div><div><div class="hd"><h2>A prompt to use today</h2></div><p class="m">For {e(T['prompt']['for'].lower())}</p><p class="an" id="pr" style="margin:10px 0 14px;font-size:16.5px">{e(T['prompt']['prompt'])}</p><button class="bt" data-copy="#pr">Copy the prompt</button></div></div></section>{news()}''','')
    PK={'Marketing':('pack-6','Business and freelancing prompts'),'Finance':('learn-work','Tasks at work, step by step'),'Sales':('pack-6','Business and freelancing prompts'),'Founders and leaders':('pack-6','Business and freelancing prompts')}
    you=''.join(f'<article class="yu" data-t="{" ".join(s["touches"])}" data-id="{u(s)}"><p class="k">{s["kicker"]}</p><h3><a href="{u(s)}">{s["head"]}</a></h3><p>{s["you"][0]}</p><p class="ch"><b>What you can do.</b> {s["do"][0]}</p><div class="ft"><span class="m">{mins(s)} min read</span>{save(u(s),s["head"])}</div></article>' for s in st)
    P['for-you']=("For you","Your role, your interests and the stories that affect you.",f'''<div class="w pg"><h1>For you</h1><p class="deck">Tell this page your role and what you care about. It remembers on this device, with no account.</p></div>
<section class="w s2"><div class="two b"><div><h2 class="sh">What you care about</h2>{chips("What you care about")}<h2 class="sh" style="margin-top:26px">Your work</h2>{ROLE}</div><div><h2 class="sh" id="yh">How today affects you</h2><div id="ys">{you}</div></div></div></section>
<section class="sec w" id="do"><div class="hd"><h2>One thing to do today</h2></div><div class="an dob">{DOC}</div></section>
<section class="sec w"><div class="hd"><h2>Next for your role</h2></div><div class="sts" >{"".join(f'<article><h3><a href="{a}">{b}</a></h3><p>{c}</p></article>' for a,b,c in(("job-score.html","Score your own job","Ten questions on your week, two scores."),("pack-5.html","Work and career prompts","Fill in your details, then copy."),("learn-work.html","Tasks at work","Each one in steps, with the prompt for each."),("work.html","Compare all ten roles","How exposed each one is, and what to learn.")))}</div></section>''',RJS)
    P['saved']=("Saved","Stories, tools and prompts you saved on this device.",'''<div class="w pg"><h1>Saved</h1><p class="deck">Kept on this device. No account needed.</p></div><section class="w s2"><div id="sl"></div><div id="se" class="an"><p class="h">Nothing saved yet</p><p>Press Save on any story, tool or prompt pack, and it waits for you here.</p><p style="margin-top:16px"><a class="bt" href="index.html">Go to today’s briefing</a></p></div></section><section class="sec w" id="hr" hidden><div class="hd"><h2>Read recently</h2><button class="tb" id="clr">Clear</button></div><div id="hl2"></div></section>''','')
    P['signin']=("Sign in","How sign-in would look. It is not connected in this preview.",'''<div class="w pg"><div class="sg2"><div><p class="an sm" style="margin:0 0 26px"><b>Not connected in this preview.</b> This screen shows how sign-in would look. It can’t take your email address.</p><h1>Sign in</h1><p class="deck" style="margin-bottom:24px">Enter your email address and we send you a link. There is no password to remember.</p><form id="sf"><div class="fld"><label for="em">Email address</label><input class="in" id="em" type="email" disabled placeholder="you@example.com"></div><button class="bt p" type="button" disabled>Email me a link</button></form></div>
<div><h2 class="sh">What an account would add</h2><ul class="tick"><li>Your saved stories on your phone and your computer</li><li>A morning email with only the stories for your role</li><li>Your place kept when you change device</li><li>Your job scores over time</li></ul><h2 class="sh" style="margin-top:30px">What works now, without one</h2><ul class="tick"><li>Every story, tool and prompt</li><li>Saving, search and your role, on this device</li><li>The weekly newsletter, by email</li></ul><p style="margin-top:20px"><a class="bt" href="for-you.html">Choose your role</a></p></div></div></div>''','')
    # search index
    IX=[dict(u=u(s),t=s['head'],k='Story',d=f'{s["kicker"]}. {s["line"]}',s=' '.join([s['kicker'],PL[s['id']],s['deck'],*s['what'],*s['why'],*s['you'],*s['touches']])) for s in st]
    IX+=[dict(u=f'today.html#b-{b["id"]}',t=b['h'],k='In brief',d=f'{b["k"]}, {b["pl"]}.',s=' '.join([b['f'],b['c'],b['s'],b['t']])) for b in B]
    IX+=[dict(u='issue-17.html' if i['no']==17 else i['url'],t=i['title'],k='Newsletter',d=f'Issue {i["no"]}, {day(i["date"])}',s=i['sum']) for i in ISS]
    return IX
KIND=lambda n:'Tool' if n in('work-wrapped','buffett','brain-gym','job-score','check','human-line') else 'Prompts' if n.startswith('pack') or n=='prompts' else 'Guide' if n in('learn','learn-work','learn-life','course') else 'Page'
def rest(P,IX):
    for n,(t,d,b,_) in P.items():
        if n.startswith(('story-','issue-')) or n in('index','approve','today','saved','signin','for-you'):continue
        IX.append(dict(u=n+'.html',t=t,k=KIND(n),d=d,s=' '.join(re.findall(r'<summary><span><b>(.*?)</b>',b))[:3000]))
        if n.startswith('pack') or KIND(n)=='Tool':P[n]=(t,d,re.sub(r'(<p class="deck">.*?</p>)',lambda m:m[1]+f'<div class="svp">{save(n+".html",t)}</div>',b,1,flags=re.S),_)
    for i in IX:
        for k in('t','d','s'):i[k]=html.unescape(re.sub('<[^>]+>','',i[k])).replace("'",'’')
        i['s']=i['s'].lower()
