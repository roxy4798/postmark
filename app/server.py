"""Lusi: warp threads, held taut.

A personal agent that lives on a Fly Sprite. GitHub issues and letters
arrive through a Sprites connector (the credential never enters this
machine). Each promise becomes one band of cloth. The band pattern is
computed from the sender's exact words, so changing one word changes
the cloth. A gold thread verifies: drag it across and each row either
knots shut (words match their pattern) or snags on a held-back message.
Gold means one thing only, verified exact words. Madder means one
thing only, a message held back. The owner decides. Stdlib, Rp0.
"""
import hashlib, html, hmac, json, os, secrets
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from engine import seed
from connector import Gateway

P = seed(); G = Gateway()
NAME = "Lusi"

CSS = """
:root{
 --ground:#fcfcfa; --ink:#171c33; --ink2:#4a5170; --faint:#7d84a0;
 --rule:#d9dcea; --warp:#26336f; --warp2:#42539f; --warp3:#8d99c9; --warp4:#ccd3ec;
 --gold:#8a6408; --madder:#a63a2e; --panel:#f1f2f8;
 --sans:"Helvetica Neue",Helvetica,Arial,"Liberation Sans",system-ui,sans-serif;
 --cond:"Arial Narrow","Liberation Sans Narrow","Helvetica Neue Condensed",Arial,sans-serif;
 --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
 color-scheme:light;
}
html[data-theme=dark]{
 --ground:#10142a; --ink:#eceef8; --ink2:#aab1cf; --faint:#7d84a0;
 --rule:#2a3157; --warp:#93a2dd; --warp2:#6678bd; --warp3:#3d4a86; --warp4:#232c55;
 --gold:#d9a521; --madder:#e07868; --panel:#171d3d;
 color-scheme:dark;
}
*{box-sizing:border-box}
html,body{overflow-x:clip}
body{margin:0;background:var(--ground);color:var(--ink);font-family:var(--sans);font-size:15px;
 font-variant-numeric:tabular-nums lining-nums;-webkit-font-smoothing:antialiased}
::selection{background:var(--warp);color:var(--ground)}
:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
button{font-family:var(--sans)}
.skip{position:absolute;left:-999px;top:0;background:var(--ink);color:var(--ground);padding:10px 16px;z-index:60}
.skip:focus{left:0}
/* header: one rule, no hero */
.top{display:flex;align-items:baseline;gap:18px;padding:22px 34px 16px;border-bottom:3px solid var(--ink);flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:12px;text-decoration:none;color:var(--ink)}
.mark{width:34px;height:34px;flex:none}
.wordmark{font-size:34px;font-weight:800;letter-spacing:-.04em;line-height:1}
.top .what{font-size:14.5px;color:var(--ink2);max-width:44ch;line-height:1.45}
.top .right{margin-left:auto;display:flex;align-items:center;gap:20px}
.counts{font-family:var(--cond);font-size:14px;letter-spacing:.04em;color:var(--ink2);text-align:right;line-height:1.5}
.counts b{color:var(--ink);font-size:17px}
.iconbtn{width:42px;height:42px;border:1.5px solid var(--rule);background:none;color:var(--ink2);
 cursor:pointer;display:grid;place-items:center;border-radius:50%}
.iconbtn:hover{border-color:var(--ink);color:var(--ink)}
/* the loom */
.loom{max-width:1320px;margin:0 auto;padding:0 34px}
.loom-head{display:flex;align-items:baseline;gap:22px;flex-wrap:wrap;padding:30px 0 6px}
.loom-head h1{font-size:clamp(30px,4.4vw,52px);letter-spacing:-.035em;font-weight:800;margin:0;line-height:1.02}
.loom-head .sub{color:var(--ink2);font-size:14.5px;max-width:52ch;line-height:1.55}
.tools{display:flex;gap:8px;flex-wrap:wrap;margin-left:auto;align-items:center;padding-top:8px}
.pill{font-size:13.5px;font-weight:650;padding:0 15px;height:42px;cursor:pointer;
 border:1.5px solid var(--rule);background:none;color:var(--ink2);border-radius:999px}
.pill:hover{border-color:var(--ink);color:var(--ink)}
.pill[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:var(--ground)}
.search{display:flex;align-items:center;gap:8px;border:1.5px solid var(--rule);border-radius:999px;padding:0 15px;min-height:42px}
.search input{border:0!important;background:none;padding:0;color:var(--ink);font-family:var(--sans);font-size:14.5px;width:150px;min-height:40px}
.search input:focus{outline:none}
/* gold verification thread */
.verify{margin:20px 0 4px;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:14px 0 16px}
.verify label{display:flex;justify-content:space-between;gap:16px;font-size:13.5px;font-weight:700;color:var(--ink)}
.verify label span{font-weight:500;color:var(--ink2)}
.verify input[type=range]{width:100%;margin:12px 0 2px;accent-color:var(--gold);height:32px;cursor:ew-resize}
.verify .vmsg{font-family:var(--mono);font-size:12.5px;color:var(--ink2);min-height:18px}
.verify .vmsg b{color:var(--gold)}
/* cloth bands: one promise each */
.cloth{border-bottom:3px solid var(--ink)}
.band{border-top:1px solid var(--rule);padding:18px 0 0;animation:weave .55s cubic-bezier(.16,1,.3,1) both;
 animation-delay:calc(var(--i,0)*55ms)}
@keyframes weave{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
.band-top{display:grid;grid-template-columns:150px minmax(0,1fr) auto;gap:24px;align-items:start;width:100%;
 text-align:left;background:none;border:0;padding:0 0 12px;cursor:pointer;color:var(--ink)}
.index{font-family:var(--cond);letter-spacing:.03em;line-height:1.45}
.index .no{font-family:var(--mono);font-size:11.5px;color:var(--faint)}
.index .who{font-size:19px;font-weight:800;letter-spacing:0;display:block}
.index .when{font-size:14px;color:var(--ink2);display:block;white-space:nowrap}
.index .date{display:block;font-family:var(--mono);font-size:11.5px;color:var(--faint);white-space:nowrap}
.index .when.late{color:var(--ink);font-weight:800;box-shadow:inset 0 -3px 0 var(--ink)}
.words{font-size:clamp(19px,2.3vw,27px);font-weight:700;letter-spacing:-.02em;line-height:1.28;overflow-wrap:anywhere}
.band.kept .words{color:var(--faint);text-decoration:line-through;text-decoration-thickness:2px}
.meta{font-size:13px;color:var(--ink2);margin-top:7px;line-height:1.55}
.state{font-family:var(--cond);font-size:14px;font-weight:700;letter-spacing:.05em;text-align:right;white-space:nowrap}
.state .risk{display:block;font-family:var(--mono);font-size:11.5px;font-weight:400;color:var(--faint);margin-top:4px}
.weave{display:block;width:100%;height:44px}
.band .knot{opacity:0;transition:opacity .18s ease}
.band.verified .knot{opacity:1}
.band .vtag{font-family:var(--mono);font-size:11.5px;color:var(--gold);font-weight:700;opacity:0;transition:opacity .18s ease}
.band.verified .vtag{opacity:1}
.detail{display:none;padding:6px 0 22px 174px;max-width:860px}
.band.open .detail{display:block;animation:linein .22s ease both}
@keyframes linein{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:none}}
.detail h3{font-size:12.5px;font-weight:800;letter-spacing:.06em;color:var(--faint);margin:20px 0 8px;text-transform:uppercase}
.source{font-size:16px;line-height:1.7;color:var(--ink2);margin:0;border-left:3px solid var(--warp);padding-left:16px}
.source mark{background:var(--warp4);color:var(--ink);padding:1px 3px}
.q{font-size:15px;line-height:1.6;color:var(--ink2);margin:0 0 8px}
.facts{font-size:13.5px;line-height:1.75;color:var(--ink2)}
.facts b{color:var(--ink)}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:20px}
.btn{font-size:14.5px;font-weight:700;padding:12px 20px;min-height:46px;border-radius:999px;cursor:pointer;
 border:2px solid var(--ink);background:var(--ink);color:var(--ground);transition:transform .12s ease}
.btn:active{transform:scale(.97)}
.btn.ghost{background:transparent;color:var(--ink);border-color:var(--rule)}
.btn.ghost:hover{border-color:var(--ink)}
.btn:disabled{opacity:.55;cursor:wait}
.out{display:none;margin-top:18px;border:2px dashed var(--warp2);padding:18px 20px;font-size:14.5px;
 line-height:1.66;white-space:pre-wrap;max-width:860px}
.out.show{display:block;animation:linein .2s ease both}
.out .btn{margin-top:12px}
.empty{padding:44px 0;color:var(--ink2);font-size:16px;line-height:1.6}
.keys{font-size:12.5px;color:var(--faint);padding:16px 0 0}
kbd{font-family:var(--mono);font-size:11px;border:1px solid var(--rule);border-bottom-width:2px;
 border-radius:4px;padding:1px 5px;background:var(--panel);color:var(--ink2)}
/* held back: snapped madder threads, never woven in */
.held{margin-top:44px}
.held h2,.lower h2{font-size:26px;letter-spacing:-.025em;font-weight:800;margin:0}
.note{font-size:14px;line-height:1.62;color:var(--ink2);margin:10px 0 0;max-width:58ch}
.note b{color:var(--ink)}
.held .item{display:grid;grid-template-columns:150px minmax(0,1fr);gap:24px;padding:14px 0;border-bottom:1px solid var(--rule);align-items:center}
.held .who{font-family:var(--cond);font-size:17px;font-weight:800}
.held .who s{text-decoration-color:var(--madder);text-decoration-thickness:3px}
.held .tag{font-family:var(--mono);font-size:11.5px;color:var(--madder);font-weight:700;display:block;margin-top:3px}
.snapped{display:block;width:100%;height:26px}
/* lower sections */
.lower{display:grid;grid-template-columns:1.05fr .95fr;gap:0;margin-top:52px;border-top:3px solid var(--ink)}
.lower section{padding:32px 36px 42px 0}
.lower section+section{border-left:1px solid var(--rule);padding-left:36px;padding-right:0}
label.f{display:block;font-size:13px;color:var(--ink2);margin-top:18px;font-weight:650}
input[type=text],input[type=password],textarea{width:100%;margin-top:7px;padding:12px 14px;
 border:1.5px solid var(--rule);border-radius:10px;background:var(--ground);color:var(--ink);
 font-family:var(--sans);font-size:15px;min-height:48px}
textarea{line-height:1.55;resize:vertical}
input:focus,textarea:focus{outline:3px solid var(--gold);outline-offset:0;border-color:transparent}
.liveprev{margin-top:14px;font-size:14px;line-height:1.65;color:var(--ink2);min-height:52px;
 background:var(--panel);padding:14px 16px}
.proofbox{margin-top:18px;font-family:var(--mono);font-size:12.5px;line-height:1.9;color:var(--ink2)}
.proofbox b{color:var(--ink)}
footer{border-top:3px solid var(--ink);margin-top:10px;padding:20px 34px 36px;display:flex;gap:26px;
 flex-wrap:wrap;font-size:13px;color:var(--ink2)}
footer b{color:var(--ink)}
footer .right{margin-left:auto;font-family:var(--mono);font-size:12px;color:var(--faint)}
.toast{position:fixed;left:50%;bottom:34px;transform:translateX(-50%) translateY(12px);background:var(--ink);
 color:var(--ground);border-radius:999px;padding:13px 22px;font-size:14px;font-weight:600;z-index:55;opacity:0;
 pointer-events:none;transition:opacity .18s ease,transform .18s cubic-bezier(.2,.8,.2,1);
 max-width:calc(100vw - 32px);text-align:center}
.toast.show{opacity:1;transform:translateX(-50%)}
@media(max-width:900px){
 .lower{grid-template-columns:1fr}
 .lower section{padding-right:0}
 .lower section+section{border-left:0;border-top:1px solid var(--rule);padding-left:0}
 .detail{padding-left:0}
 .held .item{grid-template-columns:104px minmax(0,1fr)}
}
@media(max-width:700px){
 .band-top{grid-template-columns:104px minmax(0,1fr)}
 .state{grid-column:2;text-align:left}
}
@media(max-width:560px){
 .top,.loom{padding-left:18px;padding-right:18px}
 footer{padding-left:18px;padding-right:18px}
 .search input{width:110px}
 input,textarea{font-size:16px}
 .counts{display:none}
 .band-top{grid-template-columns:82px minmax(0,1fr);gap:14px}
 .held .item{grid-template-columns:82px minmax(0,1fr);gap:14px}
 .words{font-size:18px}
}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media print{.tools,.verify,.lower,.toast,.iconbtn{display:none!important}.detail{display:block!important}}
"""

JS = """
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const out=$('#out'); let lastText='';
function toast(t){const el=$('#toast');el.textContent=t;el.classList.add('show');
 clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('show'),4200)}
function show(t,copy){lastText=t;out.textContent=t;out.classList.add('show');
 if(copy){const b=document.createElement('button');b.className='btn ghost';b.textContent='Copy';
  b.onclick=()=>navigator.clipboard&&navigator.clipboard.writeText(lastText).then(()=>b.textContent='Copied');
  out.appendChild(document.createElement('br'));out.appendChild(b)}
 out.scrollIntoView({block:'nearest',behavior:'smooth'})}
function download(name,text,type){const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
async function call(path,body,fmt,reload,copy,btn){
 if(btn)btn.disabled=true;
 try{const key=($('#owner')||{}).value||'';
  const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-Postmark-Owner':key},
   body:JSON.stringify(body||{})});const d=await r.json();
  if(!r.ok){toast('That did not work. '+(d.error||('Server said '+r.status+'.')));return}
  const msg=fmt(d); if(copy||msg.length>110)show(msg,copy); else toast(msg);
  if(reload)setTimeout(()=>location.reload(),1100);
 }catch(e){toast('Lusi did not answer. Check the connection, then try again.')}
 finally{if(btn)btn.disabled=false}}
const A={
 draft:(b,id)=>call('/api/draft',{id},d=>d.draft?d.draft:('No draft. '+d.reason),false,true,b),
 proof:b=>call('/api/connector-proof',{repo:$('#repo').value},d=>d.connected?
  ('Connector works on '+d.repo+'. The gateway answered and saw '+d.open_issues_seen+' open issues. It holds the key. This Sprite sent no Authorization header.'):
  ('Connector not checked yet. '+(d.note||'Grant the GitHub connector to this Sprite in Fly, then check again.')),false,false,b),
 import:b=>call('/api/import-github',{repo:$('#repo').value},
  d=>d.connected?('Fetched '+d.fetched+' open issues. '+d.imported+' are new here, '+d.duplicates+' were already known.'):
  ('GitHub issues did not arrive. '+(d.note||d.reason||'Check the connector, then try again.')),true,false,b),
 answered:(b,id)=>call('/api/answered',{id},()=>'Marked answered.',true,false,b),
 kept:(b,id,ix)=>call('/api/kept',{id,index:+ix,status:'kept'},()=>'Marked kept. The thread slackens.',true,false,b),
 reopen:(b,id,ix)=>call('/api/kept',{id,index:+ix,status:'open'},()=>'Reopened. Back under tension.',true,false,b),
 snooze:(b,id,ix)=>call('/api/snooze',{id,index:+ix,days:1},d=>'Moved one day. Now due '+d.due+'.',true,false,b),
 undo:b=>call('/api/undo',{},d=>'Undone. Back to '+d.letters+' sources.',true,false,b),
 forget:b=>{const t=$('#forget').value.trim();
  if(!t){toast('Type the words to forget first.');return}
  call('/api/forget',{term:t},d=>d.removed_sentences?
   ('Forgot '+d.removed_sentences+' sentences with those words. The rest is unchanged.'):
   'No sentence had those words. Nothing changed.',true,false,b)},
 post:b=>call('/api/receive',{sender:$('#sender').value,body:$('#body').value},
  d=>d.duplicate?('Already here as '+d.id+'. Nothing added.'):('Woven in as '+d.id+'.'),true,false,b),
 judge:b=>call('/api/judge',{},d=>d.passed+' of '+d.total+' checks pass on a fresh copy. '+
  d.checks.map(c=>(c.pass?'Pass: ':'FAIL: ')+c.name).join('. ')+'. '+d.note,false,false,b),
 digest:b=>call('/api/digest',{},d=>d.digest,false,true,b),
 ics:async b=>{b.disabled=true;try{const r=await fetch('/api/calendar.ics');
  download('lusi-promises.ics',await r.text(),'text/calendar');toast('Calendar file downloaded.')}
  catch(e){toast('Calendar did not download. Try again.')}finally{b.disabled=false}},
 pack:async b=>{b.disabled=true;try{const r=await fetch('/api/proof-pack');
  download('lusi-proof-pack.json',JSON.stringify(await r.json(),null,2),'application/json');
  toast('Proof pack downloaded. Anyone can re-check its hashes.')}
  catch(e){toast('Proof pack did not download. Try again.')}finally{b.disabled=false}},
};
document.addEventListener('click',e=>{const b=e.target.closest('[data-act]');if(!b)return;
 A[b.dataset.act](b,b.dataset.id,b.dataset.ix);});
/* open one band at a time */
$$('.band-top').forEach(t=>t.addEventListener('click',()=>{
 const band=t.closest('.band');const was=band.classList.contains('open');
 $$('.band').forEach(x=>x.classList.remove('open'));
 if(!was)band.classList.add('open');}));
/* filter + search */
let view='all';
function applyView(){let shown=0;const q=($('#find').value||'').trim().toLowerCase();
 $$('.band').forEach(r=>{const ok=(view==='all'||r.dataset.state===view||(view==='open'&&r.dataset.state!=='kept'))
   &&(!q||r.dataset.search.includes(q));
  r.style.display=ok?'':'none';if(ok)shown++});
 $('#empty').style.display=shown?'none':'block';
 $('#shown').textContent=shown+' threads on the loom';}
$$('.pill').forEach(v=>v.addEventListener('click',()=>{
 $$('.pill').forEach(x=>x.setAttribute('aria-pressed','false'));
 v.setAttribute('aria-pressed','true');view=v.dataset.view;applyView();}));
$('#find').addEventListener('input',applyView);
/* pull the gold thread: verify rows in order */
const slider=$('#goldthread'), vmsg=$('#vmsg');
function verify(){const bands=$$('.band').filter(r=>r.style.display!=='none');
 const n=Math.round(slider.value/100*bands.length);let last=null;
 bands.forEach((r,i)=>{const on=i<n;r.classList.toggle('verified',on);if(on)last=r});
 if(!n)vmsg.textContent='Nothing verified yet. Pull right.';
 else if(last)vmsg.innerHTML='<b>'+n+' of '+bands.length+' verified.</b> Words match pattern '+
  last.dataset.pattern+'. One changed word would change the cloth.';
 if(n===bands.length&&bands.length)vmsg.innerHTML='<b>All '+bands.length+' verified.</b> Every band matches its exact words.';}
slider.addEventListener('input',verify);
/* live extraction preview */
let prevT;
async function preview(){const body=$('#body').value.trim();const box=$('#liveprev');
 if(!body){box.textContent='Start typing. Promises show here before anything is saved.';return}
 try{const r=await fetch('/api/simulate',{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({sender:$('#sender').value||'Someone',body})});const d=await r.json();const s=d.simulated;
  if(s.duplicate){box.textContent='Already here as '+s.id+'. Adding it again changes nothing.';return}
  if(s.quarantined){box.textContent='This would be held back. It reads like an order, so Lusi keeps it and does not act on it.';return}
  let t=s.promises.length?s.promises.map(p=>'Promise: \\u201c'+p.text+'\\u201d'+(p.due?' due '+p.due:' (no due date in the text)')+' ('+p.why+')').join(' '):'No promise in those words.';
  if(s.questions.length)t+=' Unanswered: '+s.questions.join(' ');
  box.textContent=t;}catch(e){box.textContent='Preview did not load. Your text is still here.'}}
$('#body').addEventListener('input',()=>{clearTimeout(prevT);prevT=setTimeout(preview,320)});
preview();
/* theme */
const savedTheme=location.hash==='#dark'?'dark':location.hash==='#light'?'light':
 (localStorage.getItem('theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
document.documentElement.dataset.theme=savedTheme;
$('#theme').addEventListener('click',()=>{
 const next=document.documentElement.dataset.theme==='dark'?'light':'dark';
 document.documentElement.dataset.theme=next;localStorage.setItem('theme',next);});
/* keyboard */
document.addEventListener('keydown',e=>{
 if(/INPUT|TEXTAREA/.test(document.activeElement.tagName))return;
 const rows=$$('.band-top').filter(r=>r.closest('.band').style.display!=='none');
 const i=rows.findIndex(r=>r===document.activeElement);
 if(e.key==='j'&&rows[i+1])rows[i+1].focus();
 if(e.key==='k'&&rows[i-1])rows[i-1].focus();
 if(e.key==='/'){e.preventDefault();$('#find').focus()}});
applyView();
"""

MARK = """<svg class=mark viewBox="0 0 40 40" aria-hidden=true>
<rect width="40" height="40" fill="#26336f"/>
<path d="M8 0v40M16 0v40M24 0v40M32 0v40" stroke="#8d99c9" stroke-width="2.4"/>
<path d="M0 12h40M0 20h40M0 28h40" stroke="#fcfcfa" stroke-width="2.4"/>
<rect x="14" y="18" width="12" height="4" fill="#8a6408"/>
</svg>"""

def esc(x): return html.escape(str(x))

def rel(days):
    if days is None: return ("No date", "open")
    if days < 0: return (f"{-days} day{'s' if days != -1 else ''} late", "late")
    if days == 0: return ("Due today", "soon")
    if days == 1: return ("Due tomorrow", "soon")
    return (f"In {days} days", "soon" if days <= 7 else "open")

def weave_svg(text, kept=False):
    """Cloth band computed from the exact words. One warp thread per
    word, crossings from SHA-256 of the text. Change a word, change
    the cloth. Gold knot marks where verification lands."""
    h = hashlib.sha256(text.encode()).digest()
    cols, rows_n = 56, 4
    cw, rh = 1000 / cols, 44 / rows_n
    shades = ["var(--warp)", "var(--warp2)", "var(--warp3)"]
    cells = [f'<rect width="1000" height="44" fill="var(--warp4)" opacity="{0.45 if kept else 0.8}"/>']
    for r in range(rows_n):
        c = 0
        while c < cols:
            run = 2 + h[(r * 13 + c) % len(h)] % 5
            diamond = abs(c + run / 2 - cols / 2) + abs(r - 1.5) * 7
            shade = "var(--warp)" if diamond < 8 else shades[h[(c + r * 7) % len(h)] % 3]
            op = "0.4" if kept else "1"
            cells.append(f'<rect x="{c*cw:.1f}" y="{r*rh+1:.1f}" width="{run*cw-2:.1f}" height="{rh-2.4:.1f}" fill="{shade}" opacity="{op}"/>')
            c += run + (1 if h[(c + r) % len(h)] % 4 == 0 else 0)
    knot_x = (h[0] / 255) * 940 + 30
    return (f'<svg class=weave viewBox="0 0 1000 44" preserveAspectRatio="none" aria-hidden=true>'
            + "".join(cells)
            + f'<g class=knot><rect x="{knot_x:.0f}" y="17" width="28" height="10" fill="var(--gold)"/></g></svg>')

def snapped_svg(seed_text):
    h = hashlib.sha256(seed_text.encode()).digest()
    lines = []
    for i in range(9):
        y = 3 + i * 2.6; break_x = 120 + (h[i] / 255) * 700
        lines.append(f'<path d="M0 {y:.0f}h{break_x:.0f}" stroke="var(--madder)" stroke-width="1.8"/>'
                     f'<path d="M{break_x+26:.0f} {y:.0f}h{1000-break_x-26:.0f}" stroke="var(--warp3)" stroke-width="1.8"/>')
    return f'<svg class=snapped viewBox="0 0 1000 26" preserveAspectRatio="none" aria-hidden=true>{"".join(lines)}</svg>'

def page(nonce=''):
    b = P.board(); by_id = {l["id"]: l for l in P.letters}
    commits = b["commitments"]
    waiting_q = sum(len(w["questions"]) for w in b["waiting"])
    open_c = [c for c in commits if c["status"] != "kept"]
    nxt = open_c[0] if open_c else None
    if nxt:
        label, _ = rel(nxt["days_left"])
        headline = f"{esc(nxt['sender'])} is {esc(label.lower())}." if nxt["days_left"] is not None and nxt["days_left"] < 0 \
            else f"Next thread: {esc(nxt['sender'])}, {esc(label.lower())}."
    else:
        headline = "Nothing is owed to you."

    bands = ""
    for i, c in enumerate(commits):
        label, cls = rel(c["days_left"])
        state = "kept" if c["status"] == "kept" else cls
        letter = by_id[c["letter"]]
        src = esc(letter["body"]).replace(esc(c["text"]), f"<mark>{esc(c['text'])}</mark>", 1)
        questions = "".join(f"<p class=q>&ldquo;{esc(q)}&rdquo;</p>" for q in letter["questions"]) or "<p class=q>None.</p>"
        rec = c["sender_record"]
        kept_btn = (f"<button class='btn ghost' data-act=reopen data-id={c['letter']} data-ix={c['index']}>Reopen</button>"
                    if c["status"] == "kept" else
                    f"<button class='btn' data-act=kept data-id={c['letter']} data-ix={c['index']}>Mark kept</button>"
                    + (f"<button class='btn ghost' data-act=snooze data-id={c['letter']} data-ix={c['index']}>Snooze 1 day</button>" if c["due"] else ""))
        bands += f"""<article class="band{' kept' if state=='kept' else ''}" style="--i:{i}" data-state={state}
 data-pattern={c['pattern']} data-search="{esc((c['sender']+' '+c['text']+' '+label).lower())}">
<button class=band-top aria-label="{esc(label)}: {esc(c['text'])}">
<span class=index><span class=no>{c['letter']}-{c['index']} · {c['pattern'][:6]}</span>
<span class=who>{esc(c['sender'])}</span>
<span class="when{' late' if cls=='late' and state!='kept' else ''}">{esc(label)}</span>{f"<span class=date>{c['due']}</span>" if c['due'] else ''}</span>
<span><span class=words>&ldquo;{esc(c['text'])}&rdquo;</span>
<span class=meta style="display:block">{esc(c['source'])} · received {c['received']}{f" · {c['questions']} question waiting" if c['questions'] else ''} <span class=vtag>verified, words match pattern {c['pattern']}</span></span></span>
<span class=state>{'KEPT' if state=='kept' else label.upper()}<span class=risk>tension {c['risk']}/100</span></span>
</button>
{weave_svg(c['text'], state=='kept')}
<div class=detail>
<h3>Where it was said, word for word</h3><p class=source>{src}</p>
<h3>Still unanswered</h3>{questions}
<p class=facts><b>Why Lusi holds this:</b> {esc(c['why'])}. Confidence {int(c['confidence']*100)}%.
<b>Tension {c['risk']}/100:</b> {esc(c['risk_why'])}.
<b>{esc(c['sender'])} so far:</b> {rec['kept']} kept, {rec['late']} late, {rec['total']} on the loom.
Pattern <b>{c['pattern']}</b> is computed from the exact words. Change one word and the cloth changes.</p>
<div class=actions>
<button class='btn' data-act=draft data-id={c['letter']}>Draft reply</button>
{kept_btn}
<button class='btn ghost' data-act=answered data-id={c['letter']}>Mark answered</button>
</div></div></article>"""
    if not commits:
        bands = "<div class=empty>No threads yet. Add a letter or fetch GitHub issues below.</div>"

    held = "".join(f"""<div class=item><div class=who><s>{esc(q['sender'])}</s>
<span class=tag>held back {q['id']} · {q['received']}</span></div>{snapped_svg(q['id']+q['sender'])}</div>"""
                   for q in b["quarantined_letters"]) or "<p class=note>Nothing held back.</p>"

    def pill(key, title, pressed=False):
        return f"<button class=pill data-view={key} aria-pressed={'true' if pressed else 'false'}>{title}</button>"

    return f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<meta name=description content="Lusi lives on your Fly Sprite. Every promise becomes one band of cloth, patterned from the sender's exact words. Pull the gold thread to verify.">
<meta name=theme-color content="#26336f">
<title>Lusi: warp threads, held taut</title><link rel=icon href="/favicon.svg">
<link rel=manifest href="/manifest.json"><style>{CSS}</style></head><body>
<a class=skip href="#loom">Skip to the loom</a>
<header class=top>
<a class=logo href="/" aria-label="Lusi home">{MARK}<span class=wordmark>lusi</span></a>
<span class=what>Your agent on a Fly Sprite. <b>Warp threads, held taut:</b> every promise woven in, word for word.</span>
<div class=right>
<span class=counts><b>{len(b['overdue'])}</b> late · <b>{len(b['due_soon'])}</b> due in 7 days<br>
<b>{waiting_q}</b> questions waiting · <b>{b['quarantined']}</b> held back</span>
<button class=iconbtn id=theme aria-label="Toggle light and dark" title="Toggle light / dark">
<svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden=true><circle cx="12" cy="12" r="4.2" stroke="currentColor" stroke-width="2"/><path d="M12 2.5v2.4M12 19.1v2.4M2.5 12h2.4M19.1 12h2.4M5 5l1.7 1.7M17.3 17.3L19 19M19 5l-1.7 1.7M6.7 17.3L5 19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>
</div></header>

<main class=loom id=loom>
<div class=loom-head>
<div><h1>{headline}</h1>
<p class=sub>One band of cloth per promise. The pattern is computed from the exact words,
so the cloth itself is the proof. Example letters are labelled as examples in their sources.</p></div>
<div class=tools role=group aria-label="Filter the loom">
{pill('all','Everything',True)}{pill('late','Late')}{pill('soon','Due soon')}{pill('open','Open')}{pill('kept','Kept')}
<label class=search><span aria-hidden=true>⌕</span>
<input id=find type=text placeholder="Find a name or word" autocomplete=off aria-label="Find a promise"></label>
</div></div>

<div class=verify>
<label for=goldthread>Pull the gold thread to verify <span>gold means verified exact words, nothing else</span></label>
<input id=goldthread type=range min=0 max=100 value=0 step=1 aria-label="Pull to verify each band">
<div class=vmsg id=vmsg>Nothing verified yet. Pull right.</div>
</div>

<div class=cloth>{bands}
<div class=empty id=empty style="display:none">Nothing matches. Try another filter or word.</div>
</div>
<p class=keys><span id=shown>{len(commits)} threads on the loom</span> · Keys: <kbd>j</kbd> <kbd>k</kbd> move, <kbd>/</kbd> finds, click a band for proof.</p>
<div class=out id=out aria-live=polite></div>

<section class=held>
<h2>Held back</h2>
<p class=note>Messages that try to give orders never enter the cloth. Their threads are snapped and kept here.
Lusi does not act on them or draft replies from them.</p>
{held}
</section>

<div class=lower>
<section id=add>
<h2>Give Lusi a letter</h2>
<p class=note>Check the preview first. <b>Nothing is saved until you add it.</b>
English and Indonesian both work. &ldquo;I will not&rdquo; and &ldquo;saya tidak akan&rdquo; are not promises.
Secrets are removed before saving.</p>
<label class=f>From<input id=sender type=text value="Alex" autocomplete=off></label>
<label class=f>Their words<textarea id=body rows=4>Saya akan kirim fotonya besok. Paketnya sudah sampai?</textarea></label>
<div class=liveprev id=liveprev aria-live=polite></div>
<div class=actions>
<button class='btn' data-act=post>Add to Lusi</button>
<button class='btn ghost' data-act=undo>Undo</button>
</div>
<label class=f style="margin-top:30px">Forget these words<input id=forget type=text placeholder="Lantern Street" autocomplete=off></label>
<div class=actions><button class='btn ghost' data-act=forget>Forget it</button></div>
<p class=note>Only sentences with these words are removed. The rest stays as written. Undo brings them back.</p>
</section>
<section id=connector>
<h2>GitHub issues, and proof</h2>
<p class=note>Issues arrive through the Sprites connector. <b>Your key stays outside this machine</b>,
and Lusi sends no Authorization header. Proof means a real call answered.</p>
<label class=f>Repository<input id=repo type=text placeholder="owner/name" value="" autocomplete=off></label>
<div class=actions>
<button class='btn' data-act=import>Fetch open issues</button>
<button class='btn ghost' data-act=proof>Check connector</button>
</div>
<label class=f>Owner key, if this Sprite has one
<input id=owner type=password autocomplete=off placeholder="Leave empty on the public demo"></label>
<div class=proofbox>log chain <b>{'intact' if b['log_ok'] else 'BROKEN'}</b> · {b['letters']} sources · {esc(b['today'])}<br>
rules, not a model · no calls, no cost</div>
<div class=actions>
<button class='btn ghost' data-act=judge>Run the proof</button>
<button class='btn ghost' data-act=digest>Morning digest</button>
<button class='btn ghost' data-act=ics>Calendar file</button>
<button class='btn ghost' data-act=pack>Proof pack</button>
</div>
<p class=note>Run the proof checks extraction, quarantine, forget, and tamper rejection on a fresh copy.
Your board is not changed. The proof pack can be re-checked by anyone.</p>
</section>
</div>
</main>

<footer>
<span><b>lusi.</b> Warp threads, held taut.</span>
<span>Exact words in. Exact words kept.</span>
<span class=right>log chain {'intact' if b['log_ok'] else 'BROKEN'} · {b['letters']} sources · {esc(b['today'])}</span>
</footer>
<div class=toast id=toast role=status aria-live=polite></div>
<script nonce="{nonce}">{JS}</script></body></html>"""

FAVICON = (b"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>"
 b"<rect width='100' height='100' fill='#26336f'/>"
 b"<path d='M20 0v100M40 0v100M60 0v100M80 0v100' stroke='#8d99c9' stroke-width='6'/>"
 b"<path d='M0 30h100M0 50h100M0 70h100' stroke='#fcfcfa' stroke-width='6'/>"
 b"<rect x='35' y='45' width='30' height='10' fill='#8a6408'/></svg>")

MANIFEST = {"name": "Lusi", "short_name": "Lusi", "start_url": "/", "display": "standalone",
            "background_color": "#fcfcfa", "theme_color": "#26336f",
            "icons": [{"src": "/favicon.svg", "sizes": "any", "type": "image/svg+xml"}]}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _headers(self, code, ctype, n, nonce=''):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(n))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Content-Security-Policy",
            ("default-src 'self'; script-src 'nonce-%s'; style-src 'unsafe-inline'; " % nonce)
            + "img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
    def send_json(self, obj, code=200):
        data = json.dumps(obj).encode(); self._headers(code, "application/json", len(data)); self.wfile.write(data)
    def do_GET(self):
        p = urlparse(self.path).path
        owner_token = os.environ.get("POSTMARK_OWNER_TOKEN", "")
        if owner_token and p in ("/api/proof-pack", "/api/calendar.ics", "/api/letters"):
            if not hmac.compare_digest(self.headers.get("X-Postmark-Owner") or "", owner_token):
                return self.send_json({"error": "owner key required on this Sprite"}, 403)
        with P.lock:
            if p == "/":
                nonce = secrets.token_urlsafe(16); data = page(nonce).encode()
                self._headers(200, "text/html; charset=utf-8", len(data), nonce); self.wfile.write(data)
            elif p == "/api/board": self.send_json(P.board())
            elif p == "/api/letters": self.send_json({"letters": P.letters})
            elif p == "/api/proof-pack": self.send_json(P.proof_pack())
            elif p == "/api/calendar.ics":
                data = P.ics().encode(); self._headers(200, "text/calendar", len(data)); self.wfile.write(data)
            elif p == "/manifest.json": self.send_json(MANIFEST)
            elif p == "/health": self.send_json({"ok": True, "agent": NAME.lower(), "letters": len(P.letters), "log_ok": P.verify_log()})
            elif p == "/favicon.svg":
                self._headers(200, "image/svg+xml", len(FAVICON)); self.wfile.write(FAVICON)
            else: self.send_json({"error": "not found"}, 404)
    def do_POST(self):
        p = urlparse(self.path).path
        origin = self.headers.get("Origin") or ""
        if origin and urlparse(origin).netloc != (self.headers.get("Host") or ""):
            return self.send_json({"error": "cross-origin post refused"}, 403)
        owner_token = os.environ.get("POSTMARK_OWNER_TOKEN", "")
        if owner_token and p in ("/api/receive", "/api/forget", "/api/answered", "/api/undo",
                                 "/api/import-github", "/api/kept", "/api/snooze", "/api/connector-proof"):
            if not hmac.compare_digest(self.headers.get("X-Postmark-Owner") or "", owner_token):
                return self.send_json({"error": "owner key required on this Sprite"}, 403)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n < 0 or n > 65536: return self.send_json({"error": "bad length"}, 400)
            body = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(body, dict): raise ValueError("object required")
            with P.lock:
                if p == "/api/receive": self.send_json(P.receive(body.get("sender", ""), body.get("body", "")), 201)
                elif p == "/api/draft": self.send_json(P.draft_reply(body.get("id", "")))
                elif p == "/api/forget": self.send_json(P.forget(body.get("term", "")))
                elif p == "/api/simulate": self.send_json(P.simulate(body.get("sender", ""), body.get("body", "")))
                elif p == "/api/answered": self.send_json(P.mark_answered(body.get("id", "")))
                elif p == "/api/kept": self.send_json(P.set_promise_status(body.get("id", ""), body.get("index"), body.get("status", "")))
                elif p == "/api/snooze": self.send_json(P.snooze(body.get("id", ""), body.get("index"), body.get("days", 1)))
                elif p == "/api/undo": self.send_json(P.undo())
                elif p == "/api/judge": self.send_json(P.judge())
                elif p == "/api/digest": self.send_json(P.digest())
                elif p == "/api/connector-proof": self.send_json(G.proof(body.get("repo", "")))
                elif p == "/api/import-github":
                    out = G.list_issues(body.get("repo", ""))
                    if not out.get("connected"):
                        self.send_json({"connected": False, "note": out.get("reason") or out.get("note") or "connector not proven"})
                    else:
                        issues = out["body"] if isinstance(out.get("body"), list) else []
                        imported = duplicates = 0
                        for it in issues:
                            if not isinstance(it, dict) or "pull_request" in it: continue
                            sender = (it.get("user") or {}).get("login") or "github"
                            text = (it.get("title") or "") + ". " + (it.get("body") or "")
                            created = str(it.get("created_at") or "")[:10]
                            try: received = date.fromisoformat(created)
                            except ValueError: received = None
                            r = P.receive(str(sender)[:80], text.strip() or "(empty issue)", received, source="github-issue")
                            if r.get("duplicate"): duplicates += 1
                            else: imported += 1
                        self.send_json({"connected": True, "fetched": len(issues),
                                        "imported": imported, "duplicates": duplicates})
                else: self.send_json({"error": "not found"}, 404)
        except KeyError as e: self.send_json({"error": f"unknown source {e}"}, 404)
        except Exception as e: self.send_json({"error": str(e)}, 400)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
