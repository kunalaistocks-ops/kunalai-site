// kunalai.in preview, v1.1, 25 December 2026. Plain script, no library. Every page works without it except the pickers.
{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const press=(all,b)=>all.forEach(x=>x.setAttribute('aria-pressed',x===b));
// news with and without the notes
$$('.sw').forEach(w=>{const b=$$('button',w),s=w.closest('.sheet');b.forEach(x=>x.addEventListener('click',()=>{press(b,x);s.classList.remove('on','plain');void s.offsetWidth;s.classList.add(x.dataset.v)}))});
// pen marks are drawn when a sheet comes into view
if('IntersectionObserver'in window){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}}),{threshold:.2});$$('.pen').forEach(c=>io.observe(c))}
// what touches my job, money, home or business
const f=$$('[data-f]');f.forEach(b=>b.addEventListener('click',()=>{press(f,b);let n=0;$$('[data-t]').forEach(s=>{const y=b.dataset.f==='all'||s.dataset.t.split(' ').includes(b.dataset.f);s.hidden=!y;n+=y});const c=$('#count');if(c)c.textContent=n+(n===1?' story':' stories')}));
// job picker
if($('#role')&&window.rolePick!==undefined||$('#role')){const j=$('#job');rolePick(0,()=>{j.classList.remove('on');void j.offsetWidth;j.classList.add('on')})}
// myth or fact
$$('.qz li').forEach(li=>{const b=$$('button',li),n=$('.n',li);b.forEach(x=>x.addEventListener('click',()=>{press(b,x);n.hidden=false;n.textContent=(x.dataset.a===li.dataset.a?'Right. ':'Not this time. ')+li.dataset.w}))});
// copy
$$('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{const t=$(b.dataset.copy),k=b.textContent;try{await navigator.clipboard.writeText(t.textContent);b.textContent='Copied'}catch(e){const r=document.createRange();r.selectNodeContents(t);const s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Selected. Now copy it'}setTimeout(()=>b.textContent=k,2200)}));
// The Human Line scorer
const h=$('#hl');if(h){const go=()=>{const v=$$('input:checked',h).map(x=>+x.value),t=v.reduce((a,b)=>a+b,0),done=v.length===5,z=t<4?0:t<7?1:2,name=$('#task').value.trim();
$('#g').style.setProperty('--p',t*10+'%');$('#tot').textContent=done?t+' out of 10':v.length+' of 5 answered';
$('#zone').textContent=done?['Hand it off.','Team up with AI.','Hold it yourself.'][z]:'Your answer appears here.';
$('#say').textContent=done?(name?'"'+name+'": ':'')+['AI drafts and does the task. A person spot-checks.','AI drafts. A person challenges, edits and approves.','AI may inform. A person decides.'][z]:'Answer the five questions. It takes about a minute.'};
h.addEventListener('input',go);$$('[data-ex]').forEach(b=>b.addEventListener('click',()=>{const[n,...s]=b.dataset.ex.split('|');$('#task').value=n;s.forEach((v,i)=>{h.elements['f'+i][+v].checked=true});press($$('[data-ex]'),b);go()}));h.addEventListener('submit',e=>e.preventDefault());go()}
}
