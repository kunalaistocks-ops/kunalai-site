// kunalai.in v3.0: search, save, reading memory, interests. Everything is kept on this device; nothing is sent anywhere.
(()=>{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
let D={role:null,int:'all',saved:[],read:[],last:null};try{D=Object.assign(D,JSON.parse(localStorage.getItem('kunalai')||'{}'))}catch(e){}
const keep=()=>{try{localStorage.setItem('kunalai',JSON.stringify(D))}catch(e){}};
const by=u=>IX.find(i=>i.u===u),el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
let tt;const toast=t=>{const e=$('#toast');e.textContent=t;e.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>e.classList.remove('on'),2200)};
const marks=()=>{$$('[data-save]').forEach(b=>{const y=D.saved.includes(b.dataset.save);b.setAttribute('aria-pressed',y);const s=$('span',b);if(s&&!b.closest('#sl'))s.textContent=y?'Saved':'Save'});$$('[data-n]').forEach(n=>{n.hidden=!D.saved.length;n.textContent=D.saved.length});
$$('.nc[data-id],.nb').forEach(a=>a.classList.toggle('rd',D.read.includes(a.dataset.id)));const c=$('#cat');if(c){const t=+c.dataset.total,n=IX.filter(i=>(i.k==='Story'||i.k==='In brief')&&D.read.includes(i.u)).length;c.textContent=n?(n>=t?'All '+t+' read':n+' of '+t+' read'):t+' stories'}};
const readIt=u=>{D.read=[u,...D.read.filter(x=>x!==u)].slice(0,60);keep()};
const row=(i,sv)=>{const r=el('div','si2'),a=el('a');a.href=i.u;if(/^http/.test(i.u)){a.target='_blank';a.rel='noopener'}a.append(el('span','k',i.k),el('b','',i.t),el('span','m',i.d));r.append(a);if(sv){const b=el('button','sv');b.dataset.save=i.u;b.setAttribute('aria-label','Remove from saved: '+i.t);b.append(el('span','','Remove'));r.append(b)}return r};
const lists=()=>{const l=$('#sl');if(!l)return;l.textContent='';D.saved.map(by).filter(Boolean).forEach(i=>l.append(row(i,1)));$('#se').hidden=!!l.children.length;const h=$('#hl2'),v=D.read.map(by).filter(Boolean).slice(0,8);h.textContent='';v.forEach(i=>h.append(row(i)));$('#hr').hidden=!v.length};
// interests: matching stories move to the front, nothing is removed from the briefing
const sortBy=()=>{const k=D.int,hit=a=>k==='all'||a.dataset.t.split(' ').includes(k);$$('[data-int]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.int===k));
['#ss','#bs'].forEach(q=>{const w=$(q);if(!w)return;const a=[...w.children].sort((x,y)=>((x.dataset.o==99)-(y.dataset.o==99))||(hit(y)-hit(x))||(x.dataset.o-y.dataset.o));a.forEach(x=>w.append(x));if(q==='#ss'&&!w.classList.contains('al'))a.forEach((x,i)=>x.classList.toggle('ld',!i));if(w.closest('.front')&&$('.al'))a.forEach(x=>x.hidden=!hit(x))});
const y=$('#ys');if(y){const a=[...y.children];a.forEach(x=>x.hidden=!hit(x));$('#yh').textContent=k==='all'?'How today affects you':'How today affects your '+({careers:'career',business:'business',money:'money',family:'family'})[k]}
$$('[data-do]').forEach(x=>x.hidden=x.dataset.do!==(k==='all'?'careers':k))};
let hook=null;
window.front=n=>{ // runs for every page shown
marks();lists();sortBy();
const r=$('#role');if(r){if(D.role!==null&&r.options[D.role]){r.value=D.role;r.dispatchEvent(new Event('change'))}r.addEventListener('change',()=>{D.role=+r.value;keep()})}
const c=$('#cont');if(c&&D.last&&by(D.last.u)&&D.last.p>.08&&D.last.p<.85){c.hidden=false;c.href=D.last.u;c.append('Pick up where you left off',el('b','',by(D.last.u).t))}
$$('.nb').forEach(b=>b.addEventListener('toggle',()=>{if(b.open&&!D.read.includes(b.dataset.id)){readIt(b.dataset.id);marks()}}));
const m=$('#mb');if(m)m.addEventListener('click',()=>{$('#bs').classList.add('all');m.hidden=true});
$$('[data-nextdo]').forEach(b=>b.addEventListener('click',()=>{const a=$$('.dob [data-do]'),i=a.findIndex(x=>!x.hidden),t=a[(i+1)%a.length].dataset.do;$$('[data-do]').forEach(x=>x.hidden=x.dataset.do!==t)}));
const cl=$('#clr');if(cl)cl.addEventListener('click',()=>{D.read=[];D.last=null;keep();lists();marks()});
if(hook)removeEventListener('scroll',hook);hook=null;const u=n+'.html';
if(/^story-/.test(n)){readIt(u);const back=D.last&&D.last.u===u?D.last.p:0,H=()=>document.documentElement.scrollHeight-innerHeight;if(back>.08&&back<.85&&!location.hash.includes('q'))setTimeout(()=>scrollTo(0,back*H()),60);let t;hook=()=>{clearTimeout(t);t=setTimeout(()=>{D.last={u,p:H()>0?scrollY/H():0};keep()},150)};addEventListener('scroll',hook,{passive:true})}};
// search
const TRY=['Hiring','Phone prices','Children','ChatGPT','Fraud','Interview'];
const find=q=>{const o=$('#qr'),w=q.toLowerCase().replace(/'/g,'’').split(/\s+/).filter(Boolean);o.textContent='';if(!w.length){o.append(el('p','m','Try one of these'));const g=el('div','sug');TRY.forEach(t=>{const b=el('button','',t);b.dataset.q=t;g.append(b)});o.append(g);return}
const R=IX.map(i=>{const t=i.t.toLowerCase(),d=i.d.toLowerCase();let s=0;for(const x of w){const h=t.includes(x)?5:d.includes(x)?3:i.s.includes(x)?1:0;if(!h)return null;s+=h}return{i,s:s+(i.k==='Story'?.5:0)}}).filter(Boolean).sort((a,b)=>b.s-a.s);
o.append(el('p','m',R.length?R.length+(R.length===1?' result':' results')+(R.length>20?', first 20 shown':''):'Nothing matches “'+q+'”. Try a shorter or simpler word.'));R.slice(0,20).forEach(({i})=>{const a=el('a','qh');a.href=i.u;if(/^http/.test(i.u)){a.target='_blank';a.rel='noopener'}a.append(el('span','k',i.k),el('b','',i.t),el('span','m',i.d));o.append(a)})};
const open=(id,q)=>{const d=$('#'+id);if(!d.open)d.showModal?d.showModal():d.setAttribute('open','');if(id==='find'){const i=$('#q');if(q!=null)i.value=q;find(i.value);i.focus()}};
const shut=()=>$$('dialog').forEach(d=>{if(d.open)d.close?d.close():d.removeAttribute('open')});
$('#q').addEventListener('input',e=>find(e.target.value));
document.addEventListener('click',e=>{const t=e.target.closest('[data-open],[data-close],[data-q],[data-save],[data-int],dialog a');if(e.target.tagName==='DIALOG')return shut();if(!t)return;
if(t.dataset.open)open(t.dataset.open);else if('close' in t.dataset)shut();else if(t.dataset.q)open('find',t.dataset.q);else if(t.dataset.int){D.int=t.dataset.int;keep();sortBy()}
else if(t.dataset.save){const u=t.dataset.save,y=D.saved.includes(u);D.saved=y?D.saved.filter(x=>x!==u):[u,...D.saved];keep();marks();lists();toast(y?'Removed from saved':'Saved on this device')}else shut()});
if(!window.ONEFILE)window.front((location.pathname.split('/').pop()||'index').replace('.html','')||'index');
})();
