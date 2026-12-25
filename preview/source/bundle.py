"""Puts every page into one HTML file that works offline. Called by build.py with the finished pages."""
import base64,re,json,pathlib
b64=lambda p,m:f'data:{m};base64,'+base64.b64encode(p.read_bytes()).decode()
def make(H,out,P,frame,curly,IX):
    ff=lambda n,f,w:f'@font-face{{font-family:"{n}";src:url({b64(H/f,"font/woff2")}) format("woff2");font-weight:{w};font-display:swap}}'
    css='<style>'+ff('Libre Franklin','lf.woff2','400 600')+ff('Source Serif 4','ss.woff2','400 700')+(H/'pro.css').read_text()+(H/'front.css').read_text()+'</style>'
    t,d,_,_=P['index'];meta,head,foot=frame('index',t,d,'','',True)
    im=b64(H/'kunal-bw.jpg','image/jpeg')
    tp=''.join(f'<template data-p="{n}" data-t="{t}">{b.replace(chr(34)+"kunal-bw.jpg"+chr(34),chr(34)+chr(34)+" data-kb")}</template>' for n,(t,d,b,_) in P.items())
    qz=re.search(r'<script>(window\.QZ=.*?)</script>',P['job-score'][3],re.S)[1]
    js=lambda f:(H/f).read_text().replace('</script','<\\/script')
    rt='''window.ONEFILE=1;const KB="'''+im+'''";'''
    router='''(()=>{const T={};document.querySelectorAll('template[data-p]').forEach(t=>T[t.dataset.p]=t);const M=document.getElementById('main');let now='';
const UP=n=>/^story-/.test(n)?'today':/^issue-/.test(n)?'newsletter':/^pack-/.test(n)?'prompts':/^(course|learn-)/.test(n)?'learn':['buffett','check','brain-gym','job-score','work-wrapped'].includes(n)?'tools':n;
const show=(n,a,top)=>{if(!T[n])n='index';if(n!==now){M.replaceChildren(T[n].content.cloneNode(true));M.querySelectorAll('[data-kb]').forEach(i=>i.src=KB);now=n;document.title=T[n].dataset.t+' | kunalai.in';
document.querySelectorAll('nav a,.ml2 a,.bar5 a').forEach(l=>{const h=l.getAttribute('href').replace('.html',''),c=l.closest('.bar5')?h===n:h===UP(n);c?l.setAttribute('aria-current','page'):l.removeAttribute('aria-current')});
if(top)scrollTo(0,0);window.PG=n;start();window.front(n)}else if(top&&!a)scrollTo(0,0);
if(a){const e=document.getElementById(a);if(e){if(e.tagName==='DETAILS')e.open=true;setTimeout(()=>e.scrollIntoView(),30)}}};
const at=()=>{const m=/^#\\/([\\w-]+)(?:\\/([\\w-]+))?/.exec(location.hash);return m?[m[1],m[2]]:['index']};
document.addEventListener('click',e=>{const l=e.target.closest('a[href]');if(!l||e.defaultPrevented||e.ctrlKey||e.metaKey)return;const h=l.getAttribute('href');
if(h==='#main'){e.preventDefault();M.tabIndex=-1;M.focus();return}
const m=/^(?:([\\w-]+)\\.html)?(?:#([\\w-]+))?$/.exec(h);if(!m)return;e.preventDefault();const n=m[1]||now;try{history.pushState(null,'','#/'+n+(m[2]?'/'+m[2]:''))}catch(x){}show(n,m[2],true)});
addEventListener('popstate',()=>show(...at(),true));show(...at())})();'''
    ix=json.dumps(IX,ensure_ascii=False).replace('</','<\\/')
    h=curly(meta(css)+head+'<main id="main"></main>'+foot+tp)+f'<script>{rt}window.IX={ix};{qz};{js("roles.js")}\n{js("pro.js")}\n{js("front.js")}\n{router}</script></body></html>'
    out.write_text(h);print(out.name,round(len(h.encode())/1024),'KB')
