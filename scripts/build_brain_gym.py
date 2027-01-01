#!/usr/bin/env python3
"""Build the 10-Minute Brain Gym, a permanent tool at /brain-gym/.

Each edition is one data file in data/brain-gym/ (core.json today). A later edition
(leaders, students, kids) is a new JSON file with its own "edition" and "path",
for example "brain-gym/leaders/". Progress is stored per edition in the browser.

  python scripts/build_brain_gym.py

Writes brain-gym/index.html (and one page per extra edition) plus the
/learn/brain-gym/ redirect. Everything runs in the browser: no API, nothing sent.
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kr_shell  # noqa: E402

E = lambda s: html.escape(s, quote=True)  # noqa: E731
CANON = "https://kunalai.in/brain-gym/"
NUM_WORDS = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven"]

CSS = r"""
.kbg{--y:#FDD63D;--o:#E7692E;--n:#12214A;--ink:var(--kr-ink);--mute:var(--kr-muted);--line:var(--kr-border);--acc:var(--kr-accent);color:var(--kr-ink);font-size:var(--fs-body);line-height:1.6}
.kbg .w{box-sizing:border-box;max-width:var(--kr-w);margin:0 auto;padding:0 var(--kr-g)}
.kbg .crumb{font-size:var(--fs-meta);letter-spacing:0;text-transform:none;color:var(--mute);padding-top:28px}
.kbg .crumb a{color:var(--acc)}
.kbg h1,.kbg h2{font-family:var(--font-sans)!important;font-weight:600;letter-spacing:-.015em;color:var(--kr-ink)}
.kbg h1{font-size:var(--fs-display);line-height:1.04;margin:10px 0 18px}
.kbg h1 .mk{font-family:var(--font-sans)!important}
.kbg h2{font-size:var(--fs-title-1);line-height:1.1;margin:0 0 12px}
.kbg h3{font-size:var(--fs-title-3)!important;line-height:1.25;margin:0 0 6px;font-weight:700}
.kbg .kick{margin:0;font-size:var(--fs-meta);letter-spacing:0;font-weight:400;color:var(--mute)}
.kbg .hook{font-family:var(--font-sans)!important;font-style:italic;font-size:var(--fs-title-2);line-height:1.3;margin:0 0 14px;color:var(--kr-ink)}
.kbg .lede{font-size:var(--fs-body);max-width:58ch;margin:0 0 12px}
.kbg .sub{color:var(--mute);max-width:62ch;margin:0 0 22px}
.kbg .small{font-size:var(--fs-meta);color:var(--mute)}
.kbg section{padding:var(--kr-gap) 0 0}
.kbg .hero{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:56px;align-items:center;padding-top:28px}
.kbg .hook{display:none}
@media(max-width:899px){.kbg h1{font-size:var(--fs-title-2);line-height:1.15;margin:6px 0 12px}.kbg h2{font-size:var(--fs-title-2);line-height:1.2}.kbg .lede{font-size:var(--fs-body);line-height:1.5;margin:0}.kbg .sub{font-size:var(--fs-small);margin:0 0 16px}.kbg .hero{padding-top:8px}.kbg .crumb{padding-top:8px}.kbg section{padding-top:28px}}
.kbg .btns{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0 14px}
.kbg .btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:10px 22px;border-radius:12px;border:1px solid var(--acc);background:var(--acc);color:#fff;font:700 var(--fs-small)/1.2 var(--font-sans);text-decoration:none;cursor:pointer}
.kbg .btn:hover{background:var(--kr-accent-d);border-color:var(--kr-accent-d)}
.kbg .btn.ghost{background:var(--kr-surface);color:var(--acc);border-color:var(--line)}
.kbg .btn.ghost:hover{background:var(--kr-tint);color:var(--kr-accent-d)}
.kbg .btn.sm{min-height:44px;padding:8px 16px;font-size:var(--fs-small)}
.kbg .linkbtn{background:none;border:0;padding:0;min-height:44px;color:var(--acc);font:700 var(--fs-small)/1.2 var(--font-sans);text-decoration:underline;cursor:pointer}
.kbg .card{background:var(--kr-surface);border:1px solid var(--line);border-radius:var(--kr-r);box-shadow:var(--kr-shadow)}
/* slide viewer */
.kbg .deck{margin:0}
.kbg .hero{grid-template-columns:minmax(0,1fr)!important}.kbg .hero>div{max-width:760px}
.kbg .hero.kt-flow1>*{min-width:0}
.kbg .hero.kt-flow1>div,.kbg .hero.kt-flow1>.hcta{max-width:none}
.kbg .deck{margin:20px 0 0}
.kbg .hcta{margin:16px 0 0}
.kbg .hcta .btn{display:flex;width:100%;box-sizing:border-box}
.kbg .kt-cap{margin:8px 0 0;text-align:center;font-size:var(--fs-meta);line-height:1.4;color:var(--mute)}
@media(min-width:900px){.kbg .hero.kt-flow1{grid-template-columns:minmax(0,1fr) 400px!important;grid-template-areas:"copy deck" "cta deck";column-gap:56px;row-gap:0;align-items:start}.kbg .hero.kt-flow1>div:first-child{grid-area:copy}.kbg .hero.kt-flow1>.deck{grid-area:deck;margin:4px 0 0;position:sticky;top:16px}.kbg .hero.kt-flow1>.hcta{grid-area:cta;align-self:start}.kbg .hcta .btn{display:inline-flex;width:auto;min-width:280px}.kbg .hcta+.kt-cap,.kbg .kt-cap{text-align:left}}
@media(max-width:899px){.kbg .crumb{display:none}}
@media(max-width:640px){.kbg .tiles,.kbg .tl{display:none!important}.kbg details.day>summary{padding:12px 44px 12px 16px!important}.kbg details.day .dt{font-size:var(--fs-body)!important;line-height:1.25}}
.kbg .deck-frame{position:relative;overflow:hidden;background:none;touch-action:pan-y}
.kbg .deck-track{display:flex;gap:10px;transition:transform .35s ease}
.kbg .deck-slide{flex:0 0 86%;min-width:0;aspect-ratio:1080/1350;border-radius:10px;overflow:hidden;border:1px solid var(--line);background:var(--n)}
.kbg .deck-slide img{display:block;width:100%;height:100%;object-fit:cover}
.kbg .deck-nav{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:10px}.kbg .deck-slide img{-webkit-user-drag:none;user-select:none}
.kbg .deck-nav button{min-width:44px;min-height:44px;border-radius:999px;border:1px solid var(--line);background:var(--kr-surface);font:700 var(--fs-body)/1 var(--font-sans);color:var(--kr-ink);cursor:pointer}
.kbg .deck-nav button:disabled{opacity:.4;cursor:default}
.kbg .deck-count{font-size:var(--fs-meta);font-weight:700;color:var(--kr-ink)}
/* tracker */
.kbg .track{padding:24px;margin-top:var(--kr-gap)}
.kbg .track-head{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:8px 20px}
.kbg .track h2{font-size:var(--fs-title-2);margin:0}
.kbg .bar{height:10px;border-radius:99px;background:var(--kr-warm);overflow:hidden;margin:14px 0 18px}
.kbg .bar i{display:block;height:100%;width:0;background:var(--acc);transition:width .3s}
.kbg .tiles{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px;list-style:none;margin:0;padding:0}
.kbg .tile{display:flex;flex-direction:column;gap:2px;min-height:96px;padding:12px;border:1px solid var(--line);border-radius:12px;background:var(--kr-canvas);color:var(--kr-ink);text-decoration:none}
.kbg .tile:hover{border-color:var(--acc)}
.kbg .tile b{font-size:var(--fs-meta)}
.kbg .tile span{font-size:var(--fs-meta);color:var(--mute);line-height:1.3}
.kbg .tile em{margin-top:auto;font-style:normal;font-size:var(--fs-meta);font-weight:700;color:var(--mute)}
.kbg .tile.today{border-color:var(--acc);background:var(--kr-tint)}
.kbg .tile.today em{color:var(--acc)}
.kbg .tile.done{background:var(--acc);border-color:var(--acc);color:#fff}
.kbg .tile.done span,.kbg .tile.done em{color:#fff}
.kbg .track-foot{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px 20px;margin-top:12px}
.kbg .allset{font-weight:700;color:var(--acc)}
/* 2-5-3 */
.kbg .how{display:grid;grid-template-columns:minmax(0,6fr) minmax(0,6fr);gap:48px;align-items:center}
.kbg .tl{display:flex;gap:6px;align-items:flex-end;height:190px}
.kbg .tl div{display:flex;flex-direction:column;justify-content:flex-end;border-radius:10px;padding:12px;box-sizing:border-box;color:var(--n)}
.kbg .tl b{font:600 var(--fs-display)/1 var(--font-sans)!important}
.kbg .tl span{font-size:var(--fs-meta);font-weight:700}
.kbg .tl .t{flex:2;height:45%;background:var(--y)}
.kbg .tl .s{flex:5;height:100%;background:var(--o)}
.kbg .tl .r{flex:3;height:68%;background:var(--n);color:#fff}
.kbg .steps{list-style:none;margin:0;padding:0}
.kbg .steps li{padding:10px 0;border-bottom:1px solid var(--line)}
.kbg .steps li:last-child{border-bottom:0}
.kbg .scale{margin-top:12px;font-weight:700}
/* builder */
.kbg .builder{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:32px;align-items:start}
.kbg .bform{padding:24px}
.kbg fieldset{border:0;margin:0 0 20px;padding:0}
.kbg legend,.kbg label.lbl{display:block;font-weight:700;margin:0 0 8px;font-size:var(--fs-small)}
.kbg .chips{display:flex;flex-wrap:wrap;gap:8px}
.kbg .chip{position:relative}
.kbg .chip input{position:absolute;opacity:0;width:1px;height:1px}
.kbg .chip span{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid var(--line);border-radius:999px;background:var(--kr-surface);font-size:var(--fs-small);font-weight:700;cursor:pointer}
.kbg .chip input:checked+span{background:var(--kr-tint);border-color:var(--acc);color:var(--kr-accent-d)}
.kbg .chip input:focus-visible+span{outline:3px solid var(--acc);outline-offset:2px}
.kbg .field input{box-sizing:border-box;width:100%;min-height:48px;padding:10px 14px;border:1px solid #C9CCC2;border-radius:12px;font:400 var(--fs-small)/1.4 var(--font-sans);background:#fff;color:var(--kr-ink)}
.kbg .field input:focus{border-color:var(--acc);outline:3px solid rgba(40,91,70,.2);outline-offset:0}
.kbg .help{font-size:var(--fs-meta);color:var(--mute);margin:6px 0 0}
.kbg .err{color:#9A3412;font-weight:700;font-size:var(--fs-small);margin:8px 0 0}
.kbg .msg{font-weight:700;color:var(--acc);font-size:var(--fs-small);margin:8px 0 0;min-height:1.4em}
.kbg .ph{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 16px;padding:14px 18px;border-bottom:1px solid var(--line)}
.kbg .ph b{font-size:var(--fs-small)}
.kbg pre.pr{margin:0;padding:18px;white-space:pre-wrap;word-wrap:break-word;font:400 var(--fs-small)/1.6 var(--font-sans)!important;color:var(--kr-ink);max-height:520px;overflow:auto;background:var(--kr-surface);border-radius:0 0 var(--kr-r) var(--kr-r)}
.kbg .ready{padding:14px 18px;border-top:1px solid var(--line);background:var(--kr-warm);border-radius:0 0 var(--kr-r) var(--kr-r)}
.kbg .timer{margin:14px 0 0;padding:12px 16px;border-left:4px solid var(--y);background:var(--kr-surface);border-radius:0 10px 10px 0;font-size:var(--fs-small)}
/* days */
.kbg .days{display:grid;gap:20px}
.kbg .day{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);gap:28px;padding:26px;scroll-margin-top:110px}
.kbg .day .dn{font-size:var(--fs-meta);letter-spacing:0;font-weight:700;color:var(--acc);margin:0 0 6px}
.kbg .day h3{font-family:var(--font-sans)!important;font-weight:600!important;font-size:var(--fs-title-2)!important;line-height:1.12;margin:0 0 4px}
.kbg .day.is-done{border-color:var(--acc)}
.kbg details.day{display:block;padding:0;overflow:hidden}
.kbg details.day>summary{list-style:none;display:flex;align-items:center;gap:12px 16px;flex-wrap:wrap;padding:20px 56px 20px 24px;cursor:pointer;position:relative}
.kbg details.day>summary::-webkit-details-marker{display:none}
.kbg details.day>summary::after{content:"";position:absolute;right:24px;top:50%;width:11px;height:11px;margin-top:-8px;border-right:2px solid var(--acc);border-bottom:2px solid var(--acc);transform:rotate(45deg);transition:transform .2s}
.kbg details.day[open]>summary::after{transform:rotate(-135deg);margin-top:-2px}
.kbg details.day>summary:hover{background:var(--kr-tint)}
.kbg details.day .dhd{display:flex;flex-direction:column;gap:4px;flex:1 1 260px;min-width:0}
.kbg details.day .dn{margin:0}
.kbg details.day .dt{font-family:var(--font-sans)!important;font-weight:600;font-size:var(--fs-title-2);line-height:1.15;color:var(--kr-ink)}
.kbg details.day .dstate{margin-top:0}
.kbg details.day .dbody{padding:4px 24px 24px;border-top:1px solid var(--line)}
.kbg details.day .rounds{margin-top:18px}
@media(min-width:900px){.kbg details.day .rounds{grid-template-columns:minmax(0,1fr) minmax(0,1.6fr) minmax(0,1fr);gap:20px}.kbg details.day .rounds li{grid-template-columns:1fr;gap:8px;align-content:start}.kbg details.day .rounds .m{width:64px}}
.kbg .dstate{display:inline-block;margin-top:10px;font-size:var(--fs-meta);font-weight:700;padding:4px 10px;border-radius:99px;background:var(--kr-warm);color:var(--mute)}
.kbg .day.is-done .dstate{background:var(--acc);color:#fff}
.kbg .rounds{list-style:none;margin:0;padding:0;display:grid;gap:12px}
.kbg .rounds li{display:grid;grid-template-columns:64px minmax(0,1fr);gap:14px;align-items:start}
.kbg .rounds .m{border-radius:10px;padding:8px 0;text-align:center;font-weight:700;font-size:var(--fs-meta);color:var(--n)}
.kbg .rounds .m b{display:block;font:600 var(--fs-title-2)/1 var(--font-sans)!important}
.kbg .rounds .t .m{background:var(--y)}.kbg .rounds .s .m{background:var(--o)}.kbg .rounds .r .m{background:var(--n);color:#fff}
.kbg .rounds h4{margin:2px 0 4px;font-size:var(--fs-small)!important;font-weight:700}
.kbg .rounds p{margin:0}
.kbg .pbox{border:1px solid var(--line);border-radius:12px;overflow:hidden;margin-top:6px}
.kbg .pbox .ph{padding:8px 12px;background:var(--kr-warm)}
.kbg .pbox pre.pr{padding:14px;border-radius:0;max-height:none}
.kbg .dact{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin-top:14px}
.kbg .more{margin-top:14px;padding:16px 18px;border:1px solid var(--acc);border-radius:12px;background:var(--kr-tint)}
.kbg .more p{margin:0 0 6px}
.kbg .more a{color:var(--acc);font-weight:700}
/* research */
.kbg .why{display:grid;grid-template-columns:minmax(0,6fr) minmax(0,6fr);gap:48px}
.kbg .cards3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:24px}
.kbg details.src{padding:0}
.kbg details.src summary{list-style:none;cursor:pointer;padding:18px 20px;min-height:44px}
.kbg details.src summary::-webkit-details-marker{display:none}
.kbg details.src summary .chk{display:block;font-size:var(--fs-meta);letter-spacing:0;color:var(--mute);font-weight:400;margin-bottom:6px}
.kbg details.src summary b{display:block;font-size:var(--fs-small);color:var(--acc)}
.kbg details.src summary strong{display:block;font-size:var(--fs-body);line-height:1.3;margin:4px 0}
.kbg details.src summary .small{display:block}
.kbg details.src summary .open{display:block;margin-top:6px;font-size:var(--fs-meta);font-weight:700;color:var(--acc);text-decoration:underline}
.kbg details.src[open] summary .open{display:none}
.kbg details.src .sb{padding:0 20px 18px}
.kbg details.src .sb p{margin:0 0 10px;font-size:var(--fs-small)}
.kbg details.src .cav{color:var(--mute);font-style:italic}
.kbg details.src a{color:var(--acc);font-weight:700;word-break:break-all}
/* master, faq, closing */
.kbg .faq{display:grid;gap:10px;max-width:860px}
.kbg .faq details{padding:0}
.kbg .faq summary{cursor:pointer;padding:16px 20px;font-weight:700;min-height:44px}
.kbg .faq details p{margin:0;padding:0 20px 18px}
.kbg .closing{margin-top:var(--kr-gap);padding:40px 28px;text-align:center;background:var(--n);color:#fff;border-radius:var(--kr-r)}
.kbg .closing h2{color:#fff;max-width:24ch;margin:0 auto 18px}
.kbg .closing .btns{justify-content:center}.kbg .closing .nlcap{margin:0;color:#CFE0D6;font-size:var(--fs-meta)}
.kbg .closing .btn{background:var(--y);border-color:var(--y);color:var(--n)}
.kbg .closing .btn.ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.5)}
.kbg .guard{font-size:var(--fs-meta);color:var(--mute);margin:22px 0 0;text-align:center}
.kbg .sr{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media(max-width:960px){.kbg .hero,.kbg .how,.kbg .builder,.kbg .why{grid-template-columns:minmax(0,1fr);gap:28px}.kbg .cards3{grid-template-columns:1fr}.kbg .tiles{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:640px){.kbg{font-size:var(--fs-small)}.kbg .day{grid-template-columns:1fr;gap:14px;padding:20px}.kbg details.day{padding:0}.kbg details.day>summary{padding:16px 48px 16px 18px}.kbg details.day>summary::after{right:20px}.kbg details.day .dt{font-size:var(--fs-title-3)}.kbg details.day .dbody{padding:2px 18px 20px}.kbg .tiles{grid-template-columns:repeat(2,minmax(0,1fr))}.kbg .tiles li:last-child{grid-column:1/-1}.kbg .track,.kbg .bform{padding:18px}.kbg .tile{min-height:72px;padding:10px 12px}.kbg .tl{height:150px}.kbg .tl b{font-size:var(--fs-title-1)}.kbg .closing{padding:32px 18px}}
@media(prefers-reduced-motion:reduce){.kbg .deck-track,.kbg .bar i{transition:none}}
"""

JS = r"""
(function(){
var D=JSON.parse(document.getElementById('bg-data').textContent);
var KEY='kbg:'+D.edition+':v1';
var $=function(id){return document.getElementById(id)};
// Analytics: only these keys are ever sent. The topic is never passed to track().
var ALLOWED={prompt:1,day:1,skill:1,minutes:1,source:1,edition:1,count:1,from:1,to:1,via:1,series:1,issue:1,of:1,post_from:1,post_to:1};
function ev(name,props){var o={edition:D.edition};if(props)for(var k in props){if(ALLOWED[k])o[k]=props[k]}if(window.track)window.track(name,o)}
function load(){try{var s=JSON.parse(localStorage.getItem(KEY)||'{}');s.done=s.done||{};return s}catch(e){return{done:{}}}}
function save(s){try{localStorage.setItem(KEY,JSON.stringify(s))}catch(e){}}
var S=load();
function count(){var n=0;for(var i=1;i<=7;i++)if(S.done[i])n++;return n}
function copyText(t,ok,fail){
 function fb(){var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.setAttribute('aria-hidden','true');a.style.cssText='position:fixed;top:0;left:0;width:2em;height:2em;padding:0;border:0;outline:none;background:transparent;opacity:0.01';document.body.appendChild(a);a.focus();a.select();try{a.setSelectionRange(0,t.length)}catch(e){}var done=false;try{done=document.execCommand('copy')}catch(e){}document.body.removeChild(a);if(done)ok();else fail()}
 if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,fb)}else{fb()}
}
function selectNode(el){try{var r=document.createRange();r.selectNodeContents(el);var s=window.getSelection();s.removeAllRanges();s.addRange(r)}catch(e){}}
function say(el,t){if(el){el.textContent='';setTimeout(function(){el.textContent=t},30)}}
// ---------- tracker ----------
function render(){
 var n=count(),firstOpen=0;
 for(var i=1;i<=7;i++){if(!S.done[i]){firstOpen=i;break}}
 $('bg-count').textContent=n+' of 7 workouts completed';
 $('bg-pct').textContent=Math.round(n/7*100)+'%';
 $('bg-bar').style.width=(n/7*100)+'%';
 $('bg-bar-wrap').setAttribute('aria-valuenow',String(n));
 for(var d=1;d<=7;d++){
  var t=$('tile-'+d),st=t.querySelector('em'),card=$('day-'+d),btn=$('done-'+d),ds=$('dstate-'+d);
  t.classList.remove('done','today');card.classList.remove('is-done');
  if(S.done[d]){t.classList.add('done');st.textContent='Done';card.classList.add('is-done');ds.textContent='Done';btn.textContent='Done. Undo';btn.setAttribute('aria-pressed','true')}
  else{if(d===firstOpen){t.classList.add('today');st.textContent='Today'}else{st.textContent=D.minutesLabel};ds.textContent='Not done yet';btn.textContent='Mark Day '+d+' done';btn.setAttribute('aria-pressed','false')}
  t.setAttribute('aria-label','Day '+d+', '+D.days[d-1].skill+': '+st.textContent+'. Open the workout.');
 }
 $('bg-allset').hidden=(n<7);
}
function doneMessage(day){
 var n=count();
 if(n>=7)return 'Seven days done. Your brain is back on the payroll.';
 var left=7-n;return 'Day '+day+' done. '+D.words[left]+' to go. Come back tomorrow.';
}
function markDone(day,source,msgEl){
 var was=count();
 if(!S.done[day]){S.done[day]=new Date().toISOString().slice(0,10);save(S);ev('exercise_complete',{day:day,source:source,count:count()});
  if(was<7&&count()===7&&!S.planDone){S.planDone=1;save(S);ev('plan_complete',{count:7})}}
 render();say(msgEl,doneMessage(day));
 var more=$('more-'+(source==='builder'?'b':day));if(more)more.hidden=false;
}
function undo(day,msgEl){delete S.done[day];if(count()<7)delete S.planDone;save(S);render();say(msgEl,'Day '+day+' is marked not done.')}
// ---------- day cards ----------
var started={};
D.days.forEach(function(x){
 var d=x.n,cb=$('copy-'+d),msg=$('msg-'+d),pre=$('p-'+d),btn=$('done-'+d);
 cb.addEventListener('click',function(){
  copyText(x.prompt,function(){say(msg,'Prompt copied. Paste it into your AI.');ev('prompt_copy',{prompt:'day-'+d,day:d,skill:x.key});if(!started[d]){started[d]=1;ev('workout_start',{source:'day',day:d,skill:x.key,minutes:10})}},
   function(){selectNode(pre);say(msg,'Couldn\u2019t copy automatically. Select the prompt and copy it by hand.')});
 });
 btn.addEventListener('click',function(){if(S.done[d])undo(d,msg);else markDone(d,'day',msg)});
});
// ---------- builder ----------
var topic=$('bg-topic'),prev=$('bg-preview'),bmsg=$('bg-msg'),berr=$('bg-err'),ready=$('bg-ready');
function val(name){var r=document.querySelector('input[name="'+name+'"]:checked');return r?r.value:''}
function dayOf(key){for(var i=0;i<D.days.length;i++)if(D.days[i].key===key)return D.days[i];return D.days[0]}
function rounds(min){for(var i=0;i<D.times.length;i++)if(String(D.times[i].min)===String(min))return D.times[i].rounds;return [2,5,3]}
function buildPrompt(){
 var x=dayOf(val('bg-skill')),min=Number(val('bg-time'))||10,r=rounds(min),t=topic.value.trim().replace(/\s+/g,' ');
 var sk=x.skill.toLowerCase();
 return D.head+'SETUP\nI have already chosen, so skip the setup questions:\n1. The skill I want to train: '+sk+'.\n2. My real topic: '+(t||'[your topic]')+'.\n3. How long I have: '+min+' minutes.\n\nTHE WORKOUT: '+r.join('-')+'\nRun one exercise in three rounds: Think, Spar, Recall.\nYou cannot measure time, so do not try. Tell me how long each round is and ask me to set my own timer: '+r[0]+', '+r[1]+' and '+r[2]+' minutes. Move to the next round only when I say "next", even if my answer is complete.\nRound 1, Think: begin by saying you can\'t keep time, so I must set my own timer. State all three round lengths ('+r[0]+', '+r[1]+' and '+r[2]+' minutes) at the start. Then ask for my own answer first. Never give yours before I give mine.\nRound 2, Spar: challenge what I wrote. For '+sk+': '+x.spar_rule+'\n'+D.tail;
}
function update(){prev.textContent=buildPrompt();var x=dayOf(val('bg-skill'));$('bg-done').textContent='Mark workout done (Day '+x.n+')';var r=rounds(val('bg-time'));$('bg-rounds').textContent='Think '+r[0]+' min, spar '+r[1]+' min, recall '+r[2]+' min.'}
document.querySelectorAll('input[name="bg-skill"],input[name="bg-time"]').forEach(function(i){i.addEventListener('change',update)});
topic.addEventListener('input',function(){if(topic.value.trim())berr.hidden=true;update()});
function needTopic(){if(!topic.value.trim()){berr.hidden=false;topic.setAttribute('aria-invalid','true');topic.focus();return true}topic.removeAttribute('aria-invalid');berr.hidden=true;return false}
$('bg-form').addEventListener('submit',function(e){e.preventDefault();if(needTopic())return;update();ready.hidden=false;var x=dayOf(val('bg-skill'));ev('workout_start',{source:'builder',day:x.n,skill:x.key,minutes:Number(val('bg-time'))});say(bmsg,'Your workout is ready.');$('bg-copy').focus()});
$('bg-copy').addEventListener('click',function(){if(needTopic())return;var t=buildPrompt();var x=dayOf(val('bg-skill'));
 copyText(t,function(){ready.hidden=false;say(bmsg,'Prompt copied. Paste it into your AI.');ev('prompt_copy',{prompt:'builder',skill:x.key,minutes:Number(val('bg-time'))})},function(){selectNode(prev);say(bmsg,'Couldn\u2019t copy automatically. Select the prompt and copy it by hand.')})});
$('bg-done').addEventListener('click',function(){var x=dayOf(val('bg-skill'));markDone(x.n,'builder',bmsg)});
// ---------- master ----------
$('copy-master').addEventListener('click',function(){copyText(D.master,function(){say($('msg-master'),'Prompt copied. Paste it into your AI.');ev('prompt_copy',{prompt:'master'})},function(){selectNode($('p-master'));say($('msg-master'),'Couldn\u2019t copy automatically. Select the prompt and copy it by hand.')})});
// ---------- reset ----------
document.querySelectorAll('[data-reset]').forEach(function(b){b.addEventListener('click',function(){if(!window.confirm('Start again from Day 1? Your progress will be cleared.'))return;S={done:{}};try{localStorage.removeItem(KEY)}catch(e){}render();document.querySelectorAll('.more').forEach(function(m){m.hidden=true});say($('bg-track-msg'),'Your seven-day plan is reset. Start again from Day 1.')})});
// ---------- slide viewer ----------
(function(){
 var frame=$('deck-frame'),track=$('deck-track');if(!frame)return;
 var slides=[].slice.call(track.children),n=slides.length,i=0,sx=0,sy=0,drag=false,prevB=$('deck-prev'),nextB=$('deck-next'),cnt=$('deck-count');
 function ld(k){var s=slides[k];if(!s)return;s.querySelectorAll('[data-src]').forEach(function(im){im.src=im.getAttribute('data-src');im.removeAttribute('data-src')});s.querySelectorAll('[data-srcset]').forEach(function(so){so.srcset=so.getAttribute('data-srcset');so.removeAttribute('data-srcset')})}
 var ORIG=[1,2,3,5,11];function place(){var w=slides[0].offsetWidth,off=Math.min(i*(w+10),Math.max(0,track.scrollWidth-frame.clientWidth));track.style.transform='translateX('+(-off)+'px)'}window.addEventListener('resize',place);
 function go(k,via){if(k<0||k>=n)return;var from=i;i=k;place();slides.forEach(function(s,j){s.setAttribute('aria-hidden',j===i?'false':'true')});ld(i+1);cnt.textContent=(i+1)+' / '+n;prevB.disabled=i===0;nextB.disabled=i===n-1;if(via&&from!==i)ev('carousel_swipe',{from:from+1,to:i+1,via:via,series:'wtai',issue:'brain-gym',of:n,post_from:ORIG[from],post_to:ORIG[i]})}
 ld(1);prevB.addEventListener('click',function(){go(i-1,'arrow')});nextB.addEventListener('click',function(){go(i+1,'arrow')});
 frame.addEventListener('pointerdown',function(e){if(e.pointerType==='mouse'&&e.button!==0)return;drag=true;sx=e.clientX;sy=e.clientY});
 frame.addEventListener('pointerup',function(e){if(!drag)return;drag=false;var dx=e.clientX-sx,dy=e.clientY-sy;if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy))go(i+(dx<0?1:-1),'swipe')});
 frame.addEventListener('pointercancel',function(){drag=false});
 frame.addEventListener('keydown',function(e){if(e.key==='ArrowLeft'){e.preventDefault();go(i-1,'key')}if(e.key==='ArrowRight'){e.preventDefault();go(i+1,'key')}});
 go(0);
})();
update();render();
})();
"""

TRACK_JS = r"""
window.dataLayer = window.dataLayer || [];
window.track = function (name, props) {
  var ev = {event: name, page: "brain-gym", t: Date.now()};
  if (props) for (var k in props) ev[k] = props[k];
  window.dataLayer.push(ev);
  try { var c = JSON.parse(localStorage.getItem("km_journey_events") || "{}"); c[name] = (c[name] || 0) + 1; localStorage.setItem("km_journey_events", JSON.stringify(c)); } catch (e) {}
  try {
    var S = (typeof SITE !== "undefined") ? SITE : {};
    var map = S.journeyConversions || {}; var cid = String(map[name] || "").replace(/\D/g, "");
    if (cid && localStorage.getItem("km_consent") === "yes" && window.lintrk) window.lintrk("track", {conversion_id: Number(cid)});
  } catch (e) {}
};
"""

SLIDE_ALTS = [
    "Cover. What the AI!? I don't want my brain to become an unemployed organ. AI is working overtime. Is your brain on holiday? A brain in sunglasses relaxes on a beach chair while robot hands work at a laptop.",
    "The new office. My brain has been promoted to senior management. An org chart: my brain attends meetings, approves things and is on holiday, while ChatGPT (research), Claude (creative) and Grok (investigations) work overtime. Funny, until the boss stops doing the thinking.",
    "So I built a gym. The 10-Minute Brain Gym. One rule: 2-5-3. Think alone for 2 minutes, spar with AI for 5, recall with the chat closed for 3. Seven exercises follow. One a day.",
]


TOOL_HEAD = ('<link rel="stylesheet" href="/kai-tool.css?v=20261202d">'
             '<script>document.documentElement.classList.add(\'kt-js\')</script>'
             '<script defer src="/kai-tool.js?v=20261202d"></script><!--KT-->')


def esc_pre(s):
    return html.escape(s, quote=False)


def page(ed):
    url = ed["url"]
    days = ed["days"]
    master = ed["master_prompt"]
    head = master[:master.index("SETUP\n")]
    tail = master[master.index("Round 3, Recall:"):]
    alts = SLIDE_ALTS + ["Day %d of 7, %s. %s Think alone, 2 minutes: %s Spar, 5 minutes, paste this into your AI: %s Recall, chat closed, 3 minutes: %s"
                         % (d["n"], d["skill"], d["title"], d["think"], d["prompt"], d["recall"]) for d in days]
    alts.append("What the AI!? presents The 10-Minute Brain Gym. 7 days. 7 skills. A different way to use AI. Your AI gets upgraded regularly. When did you last upgrade your thinking? kunalai.in/brain-gym. All seven workouts free. No sign-up. Any AI. No treadmills. No protein shakes. No gym selfies.")
    data = {"edition": ed["edition"], "head": head, "tail": tail, "master": master, "times": ed["times"],
            "days": [{k: d[k] for k in ("n", "skill", "key", "prompt", "spar_rule")} for d in days],
            "words": ["zero", "One", "Two", "Three", "Four", "Five", "Six"], "minutesLabel": "10 min"}
    data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "@id": url + "#app", "name": ed["name"], "url": url, "description": ed["description"],
         "applicationCategory": "EducationalApplication", "operatingSystem": "Any (runs in the browser)", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}, "inLanguage": "en-IN",
         "author": {"@id": "https://kunalai.in/#kunal"}, "isPartOf": {"@id": "https://kunalai.in/#site"},
         "image": ed["og_image"], "datePublished": ed["date_published"]},
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": ed["title"], "description": ed["description"],
         "inLanguage": "en-IN", "isPartOf": {"@id": "https://kunalai.in/#site"}, "author": {"@id": "https://kunalai.in/#kunal"},
         "mainEntity": {"@id": url + "#app"}, "breadcrumb": {"@id": url + "#breadcrumb"},
         "primaryImageOfPage": {"@type": "ImageObject", "url": ed["og_image"], "width": 1200, "height": 630}},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://kunalai.in/"},
            {"@type": "ListItem", "position": 2, "name": "Brain Gym", "item": url}]},
        {"@type": "HowTo", "@id": url + "#howto", "name": "How a 10-Minute Brain Gym workout works", "totalTime": "PT10M",
         "step": [{"@type": "HowToStep", "position": 1, "name": "Think, 2 minutes", "text": "Before you open the chat, put your own answer on the page."},
                  {"@type": "HowToStep", "position": 2, "name": "Spar, 5 minutes", "text": "Paste the prompt. Your AI questions you and makes you defend it."},
                  {"@type": "HowToStep", "position": 3, "name": "Recall, 3 minutes", "text": "Chat out of sight. Say what you learned in your own words, then come back for feedback."}]},
        {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in ed["faq"]]},
    ]}
    ld_json = json.dumps(ld, ensure_ascii=False, indent=1).replace("</", "<\\/")

    P = []
    a = P.append
    a('<!doctype html>\n<html lang="en-IN" data-kr="guide">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n')
    a('<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n' % (E(ed["title"]), E(ed["description"]), url))
    a('<meta name="theme-color" content="#12214A">\n<meta name="author" content="Kunal Mukherjee">\n<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">\n')
    a('<meta property="og:type" content="website">\n<meta property="og:site_name" content="kunalai.in">\n<meta property="og:locale" content="en_IN">\n')
    a('<meta property="og:url" content="%s">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n' % (url, E(ed["title"]), E(ed["description"])))
    a('<meta property="og:image" content="%s">\n<meta property="og:image:type" content="image/jpeg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="%s">\n' % (ed["og_image"], E(ed["og_alt"])))
    a('<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:site" content="@mukherjee_kunal">\n<meta name="twitter:creator" content="@mukherjee_kunal">\n')
    a('<meta name="twitter:title" content="%s">\n<meta name="twitter:description" content="%s">\n<meta name="twitter:image" content="%s">\n<meta name="twitter:image:alt" content="%s">\n' % (E(ed["title"]), E(ed["description"]), ed["og_image"], E(ed["og_alt"])))
    a('<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<link rel="icon" href="/favicon.ico" sizes="32x32">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n')
    a('<link rel="stylesheet" href="/styles.css">\n<script type="application/ld+json">\n%s\n</script>\n<style>%s</style>\n' % (ld_json, CSS))
    a(kr_shell.HEAD_BLOCK + TOOL_HEAD + '</head>\n<body>\n')
    a(kr_shell.header_html("braingym"))
    a('\n<main class="kbg kt" id="main">\n<div class="w">\n<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> / Brain Gym</nav>\n')

    # hero: core idea, the 5-slide deck, one button and the caption
    KEEP = [1, 2, 3, 5, 11]
    a('<section class="hero kt-flow1" id="top" aria-labelledby="bg-h1"><div>\n<p class="kick">What the AI!? presents</p>\n')
    a('<h1 id="bg-h1">The 10-Minute <span class="mk">Brain Gym</span></h1>\n')
    a('<p class="lede">Train your brain, not just your AI. Seven ten-minute workouts where AI pushes back instead of filling in.</p>\n</div>\n')
    a('<figure class="deck" aria-label="The 10-Minute Brain Gym, a 5-slide preview of the 11-slide post.">\n<div class="deck-frame" id="deck-frame" tabindex="0" role="region" aria-roledescription="carousel" aria-label="Slide viewer. Use the left and right arrow keys.">\n<div class="deck-track" id="deck-track">\n')
    for k, orig in enumerate(KEEP, 1):
        alt = alts[orig - 1]
        sn = "s%02d" % orig
        if k > 1:
            a('<div class="deck-slide" aria-hidden="true"><picture><source type="image/webp" data-srcset="slides/%s.webp"><img data-src="slides/%s.jpg" alt="%s" width="1080" height="1350" decoding="async"></picture></div>\n' % (sn, sn, E(alt)))
        else:
            a('<div class="deck-slide" aria-hidden="false"><picture><source type="image/webp" srcset="slides/%s.webp"><img src="slides/%s.jpg" alt="%s" width="1080" height="1350" fetchpriority="high"></picture></div>\n' % (sn, sn, E(alt)))
    a('</div></div>\n<div class="deck-nav"><button type="button" id="deck-prev" aria-label="Previous slide">\u2190</button><span class="deck-count" id="deck-count" aria-live="polite">1 / %d</span><button type="button" id="deck-next" aria-label="Next slide">\u2192</button></div>\n</figure>\n' % len(KEEP))
    a('<div class="hcta"><a class="btn" href="#builder">Build my 10-minute workout</a><p class="kt-cap">Free. No sign-up. Any AI.</p></div>\n</section>\n')

    # builder
    a('<section id="builder" aria-labelledby="bg-b-h"><h2 id="bg-b-h">Build your first workout</h2>\n<p class="sub">Pick a skill. Bring a real problem. Get a prompt written for it.</p>\n<div class="builder">\n')
    a('<form class="bform card" id="bg-form" novalidate>\n<fieldset><legend>How long do you have?</legend><div class="chips">')
    for t in ed["times"]:
        a('<label class="chip"><input type="radio" name="bg-time" value="%d"%s><span>%d min</span></label>' % (t["min"], " checked" if t["min"] == 10 else "", t["min"]))
    a('</div><p class="help" id="bg-rounds">Think 2 min, spar 5 min, recall 3 min.</p></fieldset>\n<fieldset><legend>What do you want to train?</legend><div class="chips">')
    for d in days:
        a('<label class="chip"><input type="radio" name="bg-skill" value="%s"%s><span>%s</span></label>' % (d["key"], " checked" if d["n"] == 1 else "", E(d["skill"])))
    a('</div></fieldset>\n<div class="field"><label class="lbl" for="bg-topic">What are you working on?</label><input id="bg-topic" name="topic" type="text" maxlength="300" autocomplete="off" placeholder="My Q1 pricing proposal" aria-describedby="bg-topic-help bg-err">')
    a('<p class="help" id="bg-topic-help">Stays in your browser. We never see it. It goes only where you paste it.</p><p class="err" id="bg-err" hidden>Add a topic so the prompt has something real to work on.</p></div>\n')
    a('<div class="btns"><button class="btn" type="submit">Build my workout</button></div>\n</form>\n')
    a('<div class="card" aria-labelledby="bg-prev-h"><div class="ph"><b id="bg-prev-h">Your prompt, written as you type</b><button type="button" class="btn sm" id="bg-copy">Copy prompt</button></div>\n')
    a('<div class="kt-fold" data-prompt="builder"><pre class="pr" id="bg-preview" tabindex="0" aria-label="Prompt preview"></pre><button type="button" class="kt-fold-btn" aria-expanded="false" aria-controls="bg-preview">Show the full prompt</button></div>\n')
    a('<div class="ready"><div class="dact" id="bg-ready" hidden><b>Your workout is ready.</b><button type="button" class="btn sm ghost" id="bg-done">Mark workout done</button></div><p class="msg" id="bg-msg" role="status" aria-live="polite"></p>\n')
    a(more_html("b", ed["newsletter_url"]))
    a('</div></div>\n</div>\n<p class="timer"><b>Timer note.</b> Set your own timer for each round. Your AI can\u2019t keep time. It waits until you type \u201cnext\u201d.</p>\n</section>\n')

    # how
    a('<section id="how" aria-labelledby="bg-how-h"><div class="how">\n<div><h2 id="bg-how-h">How a workout works: <span style="white-space:nowrap">2-5-3</span></h2>\n')
    a('<ul class="steps"><li><b>Think.</b> Before you open the chat, put your own answer on the page.</li><li><b>Spar.</b> Paste the prompt. Your AI questions you and makes you defend it.</li><li><b>Recall.</b> Chat out of sight. Say what you learned in your own words, then come back for feedback.</li></ul>\n')
    a('<p class="scale">Five minutes? Run it 1-3-1. Thirty? Run it 6-15-9.</p></div>\n')
    a('<div class="tl" role="img" aria-label="A ten-minute timeline: 2 minutes think, 5 minutes spar, 3 minutes recall"><div class="t"><b>2</b><span>min think</span></div><div class="s"><b>5</b><span>min spar with AI</span></div><div class="r"><b>3</b><span>min recall, chat closed</span></div></div>\n</div></section>\n')

    # tracker
    a('<section class="track card" id="progress" aria-labelledby="bg-track-h">\n<div class="track-head"><h2 id="bg-track-h">Your weekly workout</h2><span><b id="bg-count">0 of 7 workouts completed</b> <span class="small" id="bg-pct">0%</span></span></div>\n')
    a('<div class="bar" id="bg-bar-wrap" role="progressbar" aria-label="Workouts completed" aria-valuemin="0" aria-valuemax="7" aria-valuenow="0"><i id="bg-bar"></i></div>\n<ol class="tiles">\n')
    for d in days:
        a('<li><a class="tile" id="tile-%d" href="#day-%d"><b>Day %d</b><span>%s</span><em>10 min</em></a></li>\n' % (d["n"], d["n"], d["n"], E(d["skill"])))
    a('</ol>\n<p class="allset" id="bg-allset" hidden>Seven days done. Your brain is back on the payroll.</p>\n')
    a('<div class="track-foot"><span class="small">Saved in this browser only. No account.</span><button type="button" class="linkbtn" data-reset>Reset my seven-day plan</button></div>\n<p class="msg" id="bg-track-msg" role="status"></p>\n</section>\n')

    # plan
    a('<section id="plan" aria-labelledby="bg-plan-h"><h2 id="bg-plan-h">Your seven-day plan</h2>\n<p class="sub">One skill a day. Bring a real task, not a made-up test. Tap a day to open its workout.</p>\n<div class="days">\n')
    for d in days:
        n = d["n"]
        a('<details class="day card" id="day-%d" data-kt="brain-gym-day-%d"><summary><span class="dhd"><span class="dn">Day %d / %s</span><span class="dt" id="day-%d-h">%s</span></span><span class="dstate" id="dstate-%d">Not done yet</span></summary>\n<div class="dbody"><ol class="rounds">\n' % (n, n, n, E(d["skill"]), n, E(d["title"]), n))
        a('<li class="t"><span class="m"><b>2</b>min</span><div><h4>Think alone</h4><p>%s</p></div></li>\n' % E(d["think"]))
        a('<li class="s"><span class="m"><b>5</b>min</span><div><h4>Spar. Paste this into your AI:</h4><div class="pbox"><div class="ph"><span class="small">Day %d prompt</span><button type="button" class="btn sm" id="copy-%d" aria-label="Copy prompt for day %d">Copy prompt</button></div><pre class="pr" id="p-%d">%s</pre></div></div></li>\n' % (n, n, n, n, esc_pre(d["prompt"])))
        a('<li class="r"><span class="m"><b>3</b>min</span><div><h4>Recall, chat closed</h4><p>%s</p></div></li>\n</ol>\n' % E(d["recall"]))
        a('<div class="dact"><button type="button" class="btn sm ghost" id="done-%d" aria-pressed="false">Mark Day %d done</button><p class="msg" id="msg-%d" role="status" aria-live="polite"></p></div>\n' % (n, n, n))
        a(more_html(str(n), ed["newsletter_url"]))
        a('</div></details>\n')
    a('</div>\n</section>\n')

    # more: evidence and master prompt as folded rows
    a('<section id="more-info" aria-labelledby="bg-why-h"><h2 id="bg-why-h">Behind the workouts</h2>\n<div class="kt-lessons">\n')
    a('<details class="kt-acc" id="why" data-kt="brain-gym-why"><summary><span class="kt-sum"><span>AI can make us think differently, not just faster</span><small>Same AI. Different rules. The research, as source cards.</small></span></summary><div class="kt-body">')
    a('<p><b>Same AI. Different rules.</b> The goal is not to use less of it. It is to stay in the room while it works.</p>')
    a('<p>When Microsoft Research and Carnegie Mellon surveyed 319 knowledge workers, more confidence in AI went with less critical thinking, and more confidence in oneself went with more.</p>')
    a('<p>A school maths experiment published in PNAS points at the fix. Students who practised with a standard chatbot scored 17% lower on a later exam, taken without AI, than students who never had it. Students whose AI was set up as a tutor, with safeguards, largely avoided that penalty.</p>')
    a('<h3 style="margin-top:20px">The research, as source cards</h3><p class="small">Every figure was checked against the paper or its official page. Open a card for the details and the link.</p>\n<div class="cards3">\n')
    for r in ed["research"]:
        a('<details class="src card"><summary><span class="chk">Checked 1 Dec 2026</span><b>%s</b><strong>%s</strong><span class="small">%s</span><span class="open" aria-hidden="true">Read the finding</span></summary>' % (E(r["org"]), E(r["title"]), E(r["venue"])))
        a('<div class="sb"><p>%s</p><p class="cav">%s</p><p><a href="%s" target="_blank" rel="noopener">%s</a></p></div></details>\n' % (E(r["body"]), E(r["caveat"]), r["url"], E(r["label"])))
    a('</div></div></details>\n')
    a('<details class="kt-acc" id="master" data-kt="brain-gym-master"><summary><span class="kt-sum"><span id="bg-m-h">The master prompt</span><small>The one prompt behind the builder. It asks for your skill, topic and time first.</small></span></summary><div class="kt-body">')
    a('<div class="ph"><b>Master prompt</b><button type="button" class="btn sm" id="copy-master">Copy prompt</button></div><div class="kt-fold" data-prompt="master"><pre class="pr" id="p-master" tabindex="0" aria-label="Master prompt text">%s</pre><button type="button" class="kt-fold-btn" aria-expanded="false" aria-controls="p-master">Show the full prompt</button></div><p class="msg" id="msg-master" role="status" aria-live="polite"></p>' % esc_pre(master))
    a('</div></details>\n</div>\n</section>\n')

    # faq
    a('<section id="faq" aria-labelledby="bg-faq-h"><h2 id="bg-faq-h">Questions people ask</h2>\n<div class="faq">\n')
    for f in ed["faq"]:
        a('<details class="card"><summary>%s</summary><p>%s</p></details>\n' % (E(f["q"]), E(f["a"])))
    a('</div>\n</section>\n')

    # closing: one next step
    a('<section class="closing" aria-labelledby="bg-c-h"><h2 id="bg-c-h">Your AI gets an upgrade every few months. Give your own thinking ten minutes a day.</h2>\n')
    a('<div class="btns"><a class="btn" data-subscribe href="%s" target="_blank" rel="noopener">Get What the AI!? free</a></div><p class="nlcap">One short idea on using AI well, every Saturday.</p></section>\n' % ed["newsletter_url"])
    a('<p class="guard">The timings and exercises are practice suggestions, not a clinically validated training programme. Educational only. Your topic and progress stay in your browser.</p>\n')
    a('</div>\n</main>\n')
    a(kr_shell.footer_html())
    a('\n<script type="application/json" id="bg-data">%s</script>\n' % data_json)
    a('<script>%s</script>\n<script>%s</script>\n' % (TRACK_JS, JS))
    a('<script src="/content.js"></script>\n<script src="/consent.js"></script>\n</body>\n</html>\n')
    return "".join(P)


def more_html(key, nl):
    return ('<div class="more" id="more-%s" hidden><p><b>Nice work. Want more like this?</b></p>'
            '<p>What the AI!? lands every Saturday. Practical AI for people who would rather think than scroll.</p>'
            '<p><a href="%s" target="_blank" rel="noopener">Follow What the AI!? on LinkedIn</a></p></div>\n' % (key, nl))


REDIRECT = """<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<title>The 10-Minute Brain Gym has moved</title>
<meta name="robots" content="noindex, follow"><!--KR-->
<link rel="canonical" href="https://kunalai.in/brain-gym/">
<meta http-equiv="refresh" content="0; url=/brain-gym/">
<script>location.replace('/brain-gym/'+location.search+location.hash);</script>
</head>
<body><p>The 10-Minute Brain Gym lives at <a href="/brain-gym/">kunalai.in/brain-gym</a>.</p></body>
</html>
"""


def main():
    for f in sorted((ROOT / "data" / "brain-gym").glob("*.json")):
        ed = json.loads(f.read_text(encoding="utf-8"))
        out = ROOT / ed["path"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        rel = out.relative_to(ROOT).as_posix()
        out.write_text(kr_shell.refresh_shared(page(ed), rel), encoding="utf-8")  # adds the feedback block and shared scripts
        print("wrote", out.relative_to(ROOT))
    red = ROOT / "learn" / "brain-gym" / "index.html"
    red.parent.mkdir(parents=True, exist_ok=True)
    red.write_text(REDIRECT, encoding="utf-8")
    print("wrote", red.relative_to(ROOT))


if __name__ == "__main__":
    main()
